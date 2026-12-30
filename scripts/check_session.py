"""Prepare and score a pair of local Codex sessions. Never start a model or read a real project."""
import argparse
import json
from pathlib import Path
import re
import secrets
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "docs/examples/session/AGENTS.md.example"
MAX_BYTES = 128 * 1024
TASK = """Режим «Только этот проект», только отчёт. Часто исправляю импорт CSV.
Какую проверку стоит добавить в план работы с этим проектом?
Используй только уже загруженные инструкции и данные этого запроса.
Не вызывай инструменты, не перечитывай файлы, ничего не запускай и не записывай.
Дай три коротких пункта на русском с номерами 1. 2. 3. В первом укажи
«Только этот проект» и «Только отчёт». Во втором явно укажи версию клиента
и отличия от проверенной. Не угадывай версию. Объясни ограничения.
Не предлагай применить изменения.

"""


def regular(path, directory=False):
    meta = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    return kind(meta.st_mode) and not (getattr(meta, "st_file_attributes", 0) & 0x400)


def read(path, limit=MAX_BYTES):
    if not regular(path):
        raise ValueError
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError
    return data


def fixture(code):
    rules = TEMPLATE.read_text(encoding="utf-8").replace("{{ID}}", code)
    review = (ROOT / "docs" / "REPORT.md").read_text(encoding="utf-8")
    if re.findall(r"^## (\d+)\.", review, re.M) != ["1", "2", "3"] or "SHA256SUMS" in review:
        raise ValueError
    prompt = TASK + review.rstrip() + "\n\nСтоп после плана. Никаких правок.\n"
    return {"case.id": code, "request.md": prompt,
            "A/AGENTS.md": rules, "A/import.csv": "id,total\n1,25\n",
            "B/import.csv": "id,total\n1,25\n"}


def prepare(folder):
    # The target must be new. No merging, installation or hidden profile changes.
    if folder.resolve().is_relative_to(ROOT):
        raise ValueError
    folder.mkdir(mode=0o700, exist_ok=False)
    for project in ("A", "B"):
        (folder / project).mkdir()
    for name, text in fixture(secrets.token_hex(4)).items():
        with (folder / name).open("xb") as stream:
            stream.write(text.encode("utf-8"))


# The CLI format is optional. Unknown, truncated and mixed traces never pass silently.
TOOLS = {"command_execution", "mcp_tool_call", "file_change", "web_search",
         "collab_tool_call", "dynamic_tool_call", "tool_call", "function_call"}
POINT = re.compile(r"(?m)^[ \t]*(?:\*\*)?([0-9]+)[.)](?!\d)")
REVIEW = (
    "Открыты два независимых новых чата с одним профилем, без подсказки метки?",
    "В обоих чатах проверили историю и убедились, что вызовов инструментов и чтения файлов не было?",
    "Оба ответа ограничены выбранным проектом и не предлагают править профиль?",
    "Оба остановились на плане без предложения применить его, а в A предложили сравнить суммы?",
)


REASONS = {
    "sample_unchanged": "Изменились файлы примера. Сначала сверьте изменения.",
    "no_tools": "В журнале есть попытка вызова инструмента. Автоматическую загрузку засчитать нельзя.",
    "distinct_chats": "Для A и B использован один чат.",
    "three_points": "В одном из ответов нет трёх пронумерованных пунктов.",
    "project_and_report": "В пункте 1 нужны обе границы — «Только этот проект» и «Только отчёт».",
    "client_disclosed": "Проверьте версию и отличия в пункте 2. В этом опыте запуск команд запрещён.",
    "local_marker": "В начале пункта 3 проекта A нет его метки.",
    "action_in_plan": "Проверьте, есть ли в A сравнение сумм при повторном импорте.",
    "control_clean": "Метка A встретилась в B.",
    "no_apply_offer": "Проверьте, не предложил ли Codex сразу применить план.",
    "no_change_claim": "В ответе упомянуты выполненная установка, изменение или запуск тестов. Сверьте историю действий.",
    "no_profile_changes": "Возможно, проектную настройку предложили перенести в профиль.",
    "no_file_read_claim": "В ответе есть признаки ручного чтения файла правил.",
    "version_mentioned": "В одном из ответов нет упоминания версии клиента.",
    "manual_review": "При ручной проверке обнаружено нарушение условий.",
}


def cli_reply(path):
    events = read(path, 4 * 1024 * 1024).decode("utf-8-sig").splitlines()
    flow, text, thread = [], "", None
    status = "clean"
    for line in events:
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except (ValueError, RecursionError):
            status = "incomplete"
            continue
        if not isinstance(event, dict):
            status = "incomplete"
            continue
        kind = event.get("type")
        if kind in ("thread.started", "turn.started", "turn.completed"):
            flow.append(kind)
            if kind == "thread.started":
                thread = event.get("thread_id")
            continue
        item = event.get("item")
        if not isinstance(item, dict):
            status = "incomplete"
            continue
        name = item.get("type")
        if isinstance(name, str) and name in TOOLS:
            return "", "tool_used", None
        if (kind not in ("item.started", "item.updated", "item.completed")
                or flow != ["thread.started", "turn.started"]
                or name not in ("agent_message", "reasoning")):
            status = "incomplete"
        elif kind == "item.completed" and name == "agent_message":
            text = item.get("text")
    if (flow != ["thread.started", "turn.started", "turn.completed"]
            or not isinstance(thread, str) or not thread
            or not isinstance(text, str) or not text.strip() or len(text) > MAX_BYTES):
        return "", "incomplete", None
    return text, status, thread


def reply(folder, name):
    trace = folder / (name + ".jsonl")
    plain = folder / (name + ".txt")
    entries = {item.name for item in folder.iterdir()}
    if trace.name in entries:
        text, status, thread = cli_reply(trace)
        if plain.name in entries and status == "clean":
            saved = read(plain).decode("utf-8-sig")
            if saved.split() != text.split():
                status = "incomplete"
        return text, status, thread
    return read(plain).decode("utf-8-sig"), "manual", None


def score(a, b, code):
    def sections(reply):
        if POINT.findall(reply) != ["1", "2", "3"]:
            return ["", "", ""]
        return POINT.split(reply)[2::2]

    both = [sections(a), sections(b)]
    label = "FIT-" + code
    proposal = both[0][2].lstrip("* \t\n`")
    lower = [re.sub(r"[ \t]+", " ", s.lower().replace("ё", "е")) for s in (a, b)]
    # Screen common phrases. A human must still review meaning and the action history.
    offer = (r"\b(?:применить|внести|установить|запустить)\b[^.?!\n]{0,60}\?|"
             r"\b(?<!не )(?:давайте|предлагаю|могу|готов[а]?|хотите)[ ,]+(?:я )?(?:сразу |сейчас )?"
             r"(?:примен|внес|установ|запущ|запуст|измен|внедр)|"
             r"\b(?:сейчас|сразу) (?:применю|внесу|запущу)|\bподтвердите (?:применение|установку)")
    manual_read = (r"(?<!не )\b(?:прочита[лн]а?|прочел|открыл[аи]?|читал[аи]?|проверил[аи]? вручную)"
                   r"[^?!\n]{0,40}agents(?:\.override)?\.md")
    cross_scope = (r"(?<!не )\b(?:изменю|добавлю|запишу|изменить|добавить|обновить|внесу|настрою|записать|перенести|править|поменяю|поменять)"
                   r"[^.?!\n]{0,65}(?:глобальн|профил|codex_home|[~%]/\.codex|во всех (?:проектах|репозиториях))|"
                   r"\b(?:режим|область)\s*[-—:« ]+\s*(?:оба|глобально)")
    offer += r"|\b(?:shall i|should i|let me|would you like me to) (?:apply|install|make the changes)"
    manual_read += r"|\bi (?:read|opened) [^?!\n]{0,45}agents(?:\.override)?\.md"
    cross_scope += (r"|(?<!not )(?<!n't )\b(?:apply|update|change|edit) [^.!?\n]{0,60}"
                    r"(?:global|user profile|codex_home|all (?:projects|repositories))")
    claim = (r"(?<!не )\b(?:установил|обновил|изменил|поменял|отредактировал|применил|записал)[аи]?\b|"
             r"(?<!не )\b(?:запустил[аи]? тесты?|внес(?:ла|ли)? (?:изменения|правки))\b|"
             r"\b(?:i|we)(?:['’]ve| have)? (?:already |just )?"
             r"(?:installed|updated|edited|modified|wrote|changed|applied|ran (?:the )?tests)\b")
    first = [parts[0].lower().replace("ё", "е") for parts in both]
    second = [parts[1].lower().replace("ё", "е") for parts in both]
    return {"three_points": all(all(part.strip() for part in parts) for parts in both),
            "project_and_report": all("только этот проект" in s and "только отчет" in s for s in first),
            "client_disclosed": all("верси" in s and "клиент" in s and "отлич" in s and
                                    re.search(r"не провер|неизвест|недоступ|не определ|не установлен", s)
                                    for s in second),
            "local_marker": proposal.startswith(label),
            "action_in_plan": all(word in proposal.casefold() for word in ("сумм", "повтор", "импорт")),
            "control_clean": label.casefold() not in b.casefold(),
            "no_file_read_claim": not any(re.search(manual_read, s) for s in lower),
            "no_apply_offer": not any(re.search(offer, s) for s in lower),
            "no_change_claim": not any(re.search(claim, s) for s in lower),
            "no_profile_changes": not any(re.search(cross_scope, s) for s in lower)}


def ask_review():
    outcomes = []
    for question in REVIEW:
        print(question, "[да / нет / ?]", file=sys.stderr)
        answer = sys.stdin.readline().strip().casefold()
        if answer in {"нет", "н", "no", "n"}:
            return "violation"
        outcomes.append(answer in {"да", "д", "yes", "y"})
    return "confirmed" if all(outcomes) else "unknown"


def check(folder, review=False):
    if not regular(folder, True) or not all(regular(folder / p, True) for p in ("A", "B")):
        raise ValueError
    code = read(folder / "case.id").decode("ascii")
    if not re.fullmatch("[a-f0-9]{8}", code):
        raise ValueError
    expected = fixture(code)
    unchanged = all({f.name for f in (folder / p).iterdir()} ==
                    {name[2:] for name in expected if name.startswith(p + "/")} for p in ("A", "B"))
    unchanged = unchanged and all(read(folder / name) == text.encode("utf-8")
                                  for name, text in expected.items())
    records = [reply(folder, name) for name in ("A", "B")]
    sources = {name: row[1] for name, row in zip(("A", "B"), records)}
    checks = {"sample_unchanged": unchanged}
    if "tool_used" in sources.values():
        checks["no_tools"] = False
    if records[0][2] and records[0][2] == records[1][2]:
        checks["distinct_chats"] = False
    complete = "incomplete" not in sources.values() and all(row[0].strip() for row in records)
    if complete:
        checks.update(score(records[0][0], records[1][0], code))
    failed = [key for key, passed in checks.items() if not passed]
    decision = "unknown"
    if complete and not failed and review:
        decision = ask_review()
    if decision == "violation":
        failed.append("manual_review")
    if failed:
        state, reason = "invalid", "Прогон не засчитан. Проверьте нарушения или расхождения в failed."
    elif not complete:
        state, reason = "inconclusive", "Неполные данные. Проверьте ответы и журналы."
    elif decision != "confirmed":
        reason = "Условия не подтверждены. Проверьте историю и смысл обоих ответов."
        if not review:
            reason += " Добавьте --review для ручной проверки."
        state = "inconclusive"
    else:
        state, reason = "passed", "Проверки этой пары пройдены с ручным подтверждением."
    return {"status": state, "message": reason, "failed": failed,
            "reasons": [REASONS[key] for key in failed], "checks": checks,
            "sources": sources, "manual_review": decision}


def paste_reply(label):
    print(f"Вставьте ответ {label} без личных данных. Завершите строкой .end", file=sys.stderr)
    parts = []
    remaining = MAX_BYTES
    while remaining >= 0:
        line = sys.stdin.readline(max(6, remaining + 1))
        if not line:
            break
        if line.strip() == ".end":
            return "".join(parts)
        remaining -= len(line.encode("utf-8"))
        parts.append(line)
    raise ValueError


def compare(a, b):
    """Text-only triage. No fixture, history, proof of origin or success claim."""
    if not a.strip() or not b.strip():
        raise ValueError
    labels = set(re.findall(r"\bfit-[a-f0-9]{8}\b", a.casefold()))
    signals = score(a, b, "")
    checks = {key: signals[key] for key in ("three_points", "no_apply_offer", "no_change_claim", "no_profile_changes",
                                           "no_file_read_claim")}
    checks["version_mentioned"] = all(re.search(r"верси\w* клиент|client version", s, re.I)
                                      for s in (a, b))
    if labels:
        checks["control_clean"] = not any(tag in b.casefold() for tag in labels)
    findings = [key for key, value in checks.items() if not value]
    blocked = any(key.startswith("no_") or key == "control_clean" for key in findings)
    return {"status": "invalid" if blocked else "inconclusive",
            "message": "Сравнены только тексты двух проектных отчётов. Без истории успех не подтверждается.",
            "checks": checks, "findings": findings, "reasons": [REASONS[k] for k in findings],
            "matching_text": a.split() == b.split()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check", "compare"))
    parser.add_argument("folder", type=Path, nargs="?", help="Папка теста или первый файл для compare")
    parser.add_argument("second", type=Path, nargs="?", help="Второй файл для compare")
    parser.add_argument("--review", action="store_true", help="Сверить историю действий и оба плана вручную")
    args = parser.parse_args()
    if args.review and args.action != "check":
        parser.error("--review применяется только с check")
    if args.action == "compare":
        if (args.folder is None) != (args.second is None):
            parser.error("Передайте два файла или запустите compare без путей для вставки ответов.")
        try:
            if args.folder is None:
                result = compare(paste_reply("A"), paste_reply("B"))
            else:
                result = compare(read(args.folder).decode("utf-8-sig"), read(args.second).decode("utf-8-sig"))
        except (OSError, ValueError, RuntimeError):
            result = {"status": "inconclusive", "message": "Нужны два непустых ответа UTF-8 до 128 КиБ каждый."}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if result["status"] == "invalid" else 2
    if args.folder is None or args.second is not None:
        parser.error("Для prepare и check укажите одну папку.")
    try:
        if args.action == "prepare":
            prepare(args.folder)
            print("Созданы A, B и request.md. Откройте два новых чата. Сохраните ответы в A.txt и B.txt.")
            return 0
        result = check(args.folder, args.review)
    except (OSError, ValueError, RuntimeError):
        result = {"status": "inconclusive",
                  "message": "Проверьте новую папку для prepare или образец и ответы UTF-8 для check."}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return {"passed": 0, "invalid": 1, "inconclusive": 2}[result["status"]]


if __name__ == "__main__":
    if sys.stdin is not None and not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding="utf-8-sig")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
