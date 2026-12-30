"""List, compare, plan, enable or undo Codex Fit skills. No downloads or model calls."""
import argparse
from difflib import unified_diff
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

ROOT = Path(__file__).absolute().parents[1]
NAMES = {
    "logs": "analyze-logs", "search": "search-code", "form": "test-form",
    "calls": "find-callers", "precommit": "precommit",
    "trace": "debug-stacktrace", "coverage": "check-test-coverage",
    "diff": "explain-diff", "unused": "find-unused-code", "secrets": "check-diff-safety",
    "changelog": "draft-changelog", "commit": "draft-commit", "perf": "review-performance",
    "failed": "triage-test-failures", "deps": "plan-dependency-update",
    "config": "compare-configs", "api": "check-api-compatibility",
    "conflicts": "resolve-conflicts-plan", "similar": "find-duplicate-code",
    "pr": "draft-pr", "report": "read-coverage-report", "licenses": "review-dependency-licenses",
    "sql": "read-query-plan", "todo": "triage-todos", "ci": "group-ci-errors",
    "async": "review-async", "review": "review-checklist",
    "task": "check-task", "handoff": "prepare-handoff",
    "parallel": "plan-parallel-work", "tune": "tune-parameters",
    "audit": "audit-features", "replay": "compare-replays",
}
# Profiles narrow catalog suggestions only. They are never install targets.
PROFILES = {"game-development": ("task", "tune", "replay", "audit")}
# Short requests for a new Codex chat, never shell commands.
EXAMPLES = {
    "logs": ("Сгруппируй ошибки в app.log по коду.", "Group errors in app.log by code."),
    "search": ("Где задан таймаут клиента?", "Where does the client set its timeout?"),
    "form": ("Проверь отмену в тестовой форме.", "Check Cancel on the test form."),
    "calls": ("Кто вызывает parseDate()?", "What calls parseDate()?"),
    "precommit": ("Проверь, что попадёт в коммит.", "Check what is staged for commit."),
    "trace": ("Где причина сбоя в trace.txt?", "Trace the crash in trace.txt."),
    "coverage": ("Проверяют ли тесты новую границу цены?", "Do tests check the new price limit?"),
    "diff": ("Что изменилось в расчёте скидки?", "How did this diff change discount logic?"),
    "unused": ("Используется ли oldParser()?", "Is oldParser() still in use?"),
    "secrets": ("Проверь diff на утечки без вывода значений.", "Check the diff for leaks. Hide values."),
    "changelog": ("Что добавить в CHANGELOG с v1.2?", "Draft a changelog entry since v1.2."),
    "commit": ("Предложи сообщение для текущего коммита.", "Draft a message for the staged changes."),
    "perf": ("Почему замедлился список заказов?", "Why did the order list slow down?"),
    "failed": ("Почему упали тесты корзины?", "Why did the cart tests fail?"),
    "deps": ("Составь план перехода на pytest 9.", "Plan the upgrade to pytest 9."),
    "config": ("Сравни old.json и new.json по ключам.", "Compare keys in old.json and new.json."),
    "api": ("Что сломает переименование поля id?", "Will renaming id break existing clients?"),
    "conflicts": ("Предложи план для конфликтов слияния.", "Plan how to resolve the current merge conflicts."),
    "similar": ("Где ещё так же проверяют цену?", "Find similar price checks in checkout."),
    "pr": ("Подготовь описание PR по diff с main.", "Draft the PR description from the diff with main."),
    "report": ("Какие новые строки не покрыты по lcov.info?", "Which new lines lack coverage in lcov.info?"),
    "licenses": ("Сверь лицензии новых пакетов с политикой проекта.", "Check new packages against our license policy."),
    "sql": ("Найди узкое место по плану в explain.txt.", "Find the bottleneck in explain.txt."),
    "todo": ("Какие FIXME в модуле оплаты ещё актуальны?", "Which payment FIXMEs are still relevant?"),
    "ci": ("Сгруппируй сбои сборки из ci.log.", "Group build failures in ci.log."),
    "async": ("Возможна ли гонка при отмене загрузки?", "Can cancelling the download cause a race?"),
    "review": ("Что проверить в правке расчёта налога?", "What should I review in this tax change?"),
    "task": ("Проверь задание на локальный редактор карт до начала разработки.", "Check my offline map editor brief before coding."),
    "handoff": ("Подготовь сообщение для продолжения задачи в новом чате.", "Summarize this task for a new chat."),
    "parallel": ("Можно ли параллельно менять схему данных и интерфейс?", "Can the schema and UI changes run in parallel?"),
    "tune": ("Предложи, как сравнить скорости анимации меню.", "Plan a comparison of menu animation speeds."),
    "audit": ("Какие пункты задания подтверждены этими результатами?", "Which requirements do these results verify?"),
    "replay": ("Сохранился ли рельеф после правки по этим прогонам?", "Did the terrain stay the same across these runs?"),
}
RECEIPT = ".codex-fit.json"
HELPER = "summary.py"
HELPER_ARGS = {"logs": " app.jsonl", "search": " retry.limit src", "precommit": ""}
LABELS = {
    "plan": ("Будет создан", "Will create"),
    "enable": ("Включено", "Enabled"),
    "undo": ("Удалено", "Removed"),
    "same": ("Уже есть", "Already present"),
    "absent": ("Нет в этой папке", "Already absent"),
    "unmanaged": ("Без записи Codex Fit, оставлено", "No Codex Fit receipt, kept"),
}


def exists(path, directory=True):
    """Check each component before descending. Reject links and Windows junctions."""
    if not path.is_absolute() or ".." in path.parts or path.anchor.startswith("\\\\"):
        raise ValueError
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            return False
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError
        if part != path or directory:
            if not stat.S_ISDIR(info.st_mode):
                raise ValueError
        elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 32768:
            raise ValueError
    return True


def read(path):
    if not exists(path, directory=False):
        raise ValueError
    return path.read_bytes()


def receipt(folder, key, lang, data, tool=None):
    # Bind the receipt to this location without storing the user's path.
    record = dict(format="codex-fit/recipe/1", recipe=key, lang=lang, sha256=sha256(data).hexdigest(),
                  location=sha256(os.fsencode(os.path.normcase(folder))).hexdigest())
    if tool is not None:
        record.update(format="codex-fit/recipe/2", tool_sha256=sha256(tool).hexdigest())
    return (json.dumps(record, sort_keys=True) + "\n").encode()


def verified_copy(folder, key, data):
    """Verify every file before showing a diff, reusing a bundle or removing it."""
    note = folder / RECEIPT
    expected = {folder / "SKILL.md", note}
    tool = None
    if exists(folder / HELPER, directory=False):
        if key not in HELPER_ARGS:
            raise ValueError
        expected.add(folder / HELPER)
        tool = read(folder / HELPER)
    if set(folder.iterdir()) != expected:
        raise ValueError
    stamp = read(note)
    for lang in ("ru", "en"):
        if stamp == receipt(folder, key, lang, data, tool):
            return lang, tool
    raise ValueError


def metadata(key, text):
    """Accept just the two plain YAML fields used in the bundled skills."""
    match = re.match(r"---\nname: (codex-fit-[a-z0-9]+(?:-[a-z0-9]+)*)\n"
                     r"description: ([^\r\n]+)\n---\n\n# \S", text)
    if not match or match[1] != "codex-fit-" + NAMES[key] or len(match[1]) > 64:
        raise ValueError("Invalid skill header or folder name")
    summary = match[2]
    if (not summary[0].isalpha() or summary != summary.strip() or len(summary) > 1024
            or summary.casefold() in {"yes", "no", "true", "false", "on", "off", "null"}
            or not summary.isprintable() or ":" in summary or " #" in summary):
        raise ValueError("Expected a single plain-text skill description")
    return match.groups()


def criterion(body, label):
    """Use one unambiguous single-line cell from the actual skill."""
    marker = f"**{label}**"
    match = re.search(rf"^{re.escape(marker)} — ([^|\r\n]+)$", body, re.M)
    if body.count(marker) != 1 or not match or not match[1].removesuffix(".").strip():
        raise ValueError(f"Expected one {label} criterion")
    return match[1].removesuffix(".")


def source_path(key, lang):
    """Return a repository-relative path for a registered skill only."""
    if key not in NAMES or lang not in ("ru", "en"):
        raise ValueError("Unknown skill or language")
    if lang == "ru":
        return Path("recipes") / f"{key}.md"
    return Path("skills") / ("codex-fit-" + NAMES[key]) / "SKILL.md"


def catalog(lang, profile=None):
    """Render the public selection guide from local recipes, without opening a user profile."""
    if lang not in ("ru", "en"):
        raise ValueError("Invalid catalog language")
    if profile is not None and profile not in PROFILES:
        raise ValueError("Invalid catalog profile")
    ru = lang == "ru"
    rows = []
    for key in (NAMES if profile is None else PROFILES[profile]):
        path = source_path(key, lang)
        filename = path.name if ru else "../" + path.as_posix()
        body = read(ROOT / path).decode("utf-8")
        name, _ = metadata(key, body)
        when = criterion(body, "Когда" if ru else "When")
        skip = criterion(body, "Пропустить" if ru else "Skip")
        link = filename if profile is None else "../" + filename
        rows.append(f"| [{key}]({link}) | `{name}` | {when} | {skip} |")
    table = "\n".join(rows)
    if profile == "game-development":
        return game_catalog(lang, table)
    if ru:
        return f"""# Навыки Codex Fit

[English](README.md) · [Game Development](profiles/game-development.ru.md) · [Установка и отмена](../docs/recipes.md)

**До явного выбора — только план.** Не открывай проекты, не выполняй рецепты, не раскрывай секреты, ничего не меняй и не устанавливай.

1. Если задача неясна, спроси «Что вам часто приходится делать вручную?» и дождись ответа.
2. Сравни задачи с тем, что уже дают навыки, правила `AGENTS.md` и доступные инструменты в профиле Codex. Пропусти дубли под любым именем. Если что-то не удалось проверить, отметь это и не делай вывод о нехватке.
3. Сам подбери нужные навыки, вплоть до всех {len(NAMES)}, если каждый пригодится. Начни с самых полезных. Для каждого укажи номер, ID, какой ручной шаг упростится и как это проверить. Если всё уже есть, объясни почему и остановись.
4. Отдельно подбери инструменты для повторяющихся действий. Для больших логов, поиска по коду и проверок Git перед коммитом оцени [локальные скрипты](../docs/recipes.md#helpers) `logs.py`, `search.py` и `precommit.py`. Предлагай только то, что упростит конкретную задачу. Не скачивай и не запускай программы.

{approval_guide(lang)}

| ID и файл | Имя навыка | Когда полезен | Когда пропустить |
|---|---|---|---|
{table}

{save_guide(lang)}
"""
    return f"""# Codex Fit skills

[Русский](README.ru.md) · [Game Development](profiles/game-development.md) · [Install and undo](../docs/recipes.en.md)

**Plan only until an explicit choice.** Stay out of projects. Never run recipes, expose secrets, make changes or install anything during selection.

1. If the task is unclear, ask “What do you often have to do by hand?” and wait.
2. Check what the skills, `AGENTS.md` rules and available tools in the Codex profile already cover. Skip equivalents under any name. If you cannot verify a capability, mark it unknown and avoid assuming it is missing.
3. Pick the skills that fit, even all {len(NAMES)} if each is useful. Put the most useful first. Give each a number, ID, manual step it simplifies and a way to check it. If everything is covered, explain why and stop.
4. Separately consider tools for repeated work. For large logs, code search and Git checks before a commit, consider the [local helpers](../docs/recipes.en.md#helpers) `logs.py`, `search.py` and `precommit.py`. Recommend only tools that simplify a specific task. Never download or run software during selection.

{approval_guide(lang)}

| ID and file | Skill name | When to use | Skip when |
|---|---|---|---|
{table}

{save_guide(lang)}
"""


def approval_guide(lang):
    if lang == "ru":
        return """Предложи сохранить рекомендованные навыки для всех проектов. Можно одобрить весь набор одним ответом или выбрать часть по номерам. Дождись явного согласия.
Для сохранения навыков программы не нужны. Если для задачи нужен дополнительный инструмент, объясни зачем, укажи официальный источник, права и способ удаления. Для каждого инструмента согласуй установку отдельно."""
    return """Ask the user to approve the whole recommended set of skills for all projects in one reply or choose a subset by number. Wait for explicit approval.
Saving skills needs no extra software. If the task needs an additional tool, explain why and list its official source, permissions and removal steps. Get separate approval for each tool before installing it."""


def save_guide(lang):
    if lang == "ru":
        return """Только после разрешения сохранить открой ссылки в столбце ID у выбранных навыков. Если исходник недоступен, попроси файл Markdown и остановись.
Сверь содержимое и поле `name`. Не запускай код из репозитория.
Для всех проектов сохрани исходный Markdown целиком в `~/.agents/skills/<name>/SKILL.md`, подставив имя из таблицы. Без перезаписи.
Проверь каждую копию, покажи путь, SHA-256, пример вызова `$<name>` в новом чате и способ отмены. По просьбе об отмене удали только созданный файл с совпадающим хешем."""
    return """Only after approval to save, open the ID links for chosen skills. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Verify each copy and show the path, SHA-256, an example of using `$<name>` in a new chat and how to undo. On request, undo by removing only the new file with a matching hash."""


def game_catalog(lang, table):
    """A copyable, read-only shortlist for a game or map editor."""
    if lang == "ru":
        return f"""# Game Development · разработка игр

[English](game-development.md) · [Весь каталог](../README.ru.md) · [Установка и отмена](../../docs/recipes.md#game-development)

Опишите задачу и отправьте эту страницу в Codex. Подбор ничего не устанавливает.

**Только план.** По этому чату подбери нужные навыки, вплоть до всех четырёх, если каждый пригодится. Пропускай дубли под любым именем. Если всё уже есть, остановись. Если задача неясна, задай один вопрос и дождись ответа.
При подборе не открывай проекты и ссылки, не запускай инструменты, не раскрывай секреты и ничего не меняй. Укажи номер, ID, пользу и проверку каждого предложения.

{approval_guide(lang)}

- Новая механика — `task`. Что игрок сможет сделать за первую минуту и что нужно сохранить?
- Баланс — `tune`. Как сравнить скорость прыжка при одинаковых условиях?
- После правки — `replay`. Совпадает ли карта с прежней при том же seed?
- Перед сдачей — `audit`. Какие требования к сохранению игры подтверждены?

| ID и файл | Имя навыка | Когда полезен | Когда пропустить |
|---|---|---|---|
{table}

{save_guide(lang)}
"""
    return f"""# Game Development

[Русский](game-development.ru.md) · [Full catalog](../README.md) · [Install and undo](../../docs/recipes.en.md#game-development)

Describe your task and share this page with Codex. Selection installs nothing.

**Plan only.** Use this chat to pick the skills that fit, even all four if each is useful. Skip equivalents under any name. If everything is covered, stop. If the task is unclear, ask one question and wait.
During selection, do not open projects or links, run tools, expose secrets or change anything. Give a number, ID, benefit and check for each suggestion.

{approval_guide(lang)}

- New mechanic — `task`. What should players do in the first minute and what must stay intact?
- Balancing — `tune`. How can we compare jump speeds under identical conditions?
- After a change — `replay`. Does the same seed still produce the previous map?
- Before handoff — `audit`. Which save-game requirements are verified?

| ID and file | Skill name | When to use | Skip when |
|---|---|---|---|
{table}

{save_guide(lang)}
"""


def bundled(key, lang):
    data = read(ROOT / source_path(key, lang))
    metadata(key, data.decode("utf-8"))
    return data


def bundled_tool(key):
    """Only copy reviewed bytes. Never import or execute a helper."""
    if key not in HELPER_ARGS:
        raise ValueError
    tool = read(ROOT / "tools" / (key + ".py"))
    if not tool.decode("utf-8").strip() or b"\0" in tool:
        raise ValueError
    return tool


def compare_copy(folder, key, lang, saved_hash):
    """Distinguish a release difference from a local edit. Never adopt a manual copy."""
    skill, note = folder / "SKILL.md", folder / RECEIPT
    installed = read(skill)
    managed = exists(note, directory=False)
    tool = None
    if managed:
        lang, tool = verified_copy(folder, key, installed)
    elif exists(folder / HELPER, directory=False):
        # A manually supplied Markdown hash cannot authenticate executable code.
        raise ValueError
    if saved_hash and sha256(installed).hexdigest() != saved_hash.lower():
        raise ValueError
    candidate = bundled(key, lang)
    changes = {}
    if tool is not None:
        new_tool = bundled_tool(key)
        if tool != new_tool:
            changes[HELPER] = tool, new_tool
    if installed == candidate:
        return ("different" if changes else "same"), lang, changes
    if not managed:
        other = "en" if lang == "ru" else "ru"
        if installed == bundled(key, other):
            return "same", other, None
        if not saved_hash:
            return "manual", lang, None
    metadata(key, installed.decode("utf-8"))
    changes["SKILL.md"] = installed, candidate
    return "different", lang, changes


def preview(data):
    """Escape terminal controls, including CR. Preserve differences at the end of the file."""
    text = "".join(c if c.isprintable() or c == "\n" else ascii(c)[1:-1] for c in data.decode("utf-8"))
    if not text.endswith("\n"):
        text += " [EOF]\n"
    return text.splitlines(keepends=True)


def updates(base, args):
    ru = args.lang == "ru"
    root = base / ".agents" / "skills"
    where = "~" if args.profile else ("<проект>" if ru else "<project>")
    print(("Сравнение с этой копией Codex Fit без записи" if ru else
           "Read-only comparison with this copy of Codex Fit"), "·", where + "/.agents/skills/")
    labels = {
        "same": "Совпадает" if ru else "Matches",
        "different": "Есть отличия" if ru else "Different",
        "manual": "Есть отличия, нет записи. Сверьте вручную" if ru else "Different, no receipt. Check manually",
    }
    found = failed = 0
    keys = [args.diff] if args.diff else NAMES
    for key in (keys if exists(root) else ()):
        folder = root / ("codex-fit-" + NAMES[key])
        try:
            if not exists(folder):
                continue
            status, lang, changes = compare_copy(folder, key, args.lang, args.sha256)
        except (ValueError, OSError):
            failed += 1
            print(key, "·", ("Проверка не удалась. Сверьте путь, файлы и исходный хеш." if ru else
                             "Check failed. Verify the path, files and original hash."), file=sys.stderr)
            continue
        found += 1
        files = " · " + ", ".join(changes) if changes else ""
        print(f"{key} ({lang}) · {labels[status]}{files}")
        if changes and args.diff:
            for name, (before, after) in changes.items():
                sys.stdout.writelines(unified_diff(preview(before), preview(after),
                                                   fromfile="installed/" + name, tofile="catalog/" + name, n=1))
        elif changes:
            print("  " + ("Посмотреть отличия" if ru else "Review changes"), "·", f"--diff {key}")
        elif status == "manual":
            print(("  Укажите хеш из исходной записи установки" if ru else
                   "  Use the original installation hash"), "·", f"--diff {key} --sha256 SHA256")
    if not (found or failed):
        print("В этой папке навыки из каталога не найдены." if ru else "No catalog skills found in this folder.")
    return int(bool(failed) or bool(args.diff and not found))


def inspect(base, key, lang, action, with_tools=False):
    name = "codex-fit-" + NAMES[key]
    folder = base / ".agents" / "skills" / name
    skill, note = folder / "SKILL.md", folder / RECEIPT
    if action == "undo":
        if not exists(folder):
            return "absent", folder, None, None
        if not exists(note, directory=False):
            return "unmanaged", folder, None, None
        data = read(skill)
        language, tool = verified_copy(folder, key, data)
        if language != lang:
            raise ValueError
        return action, folder, data, tool
    data = bundled(key, lang)
    tool = bundled_tool(key) if with_tools else None
    if exists(folder):
        if read(skill) != data:
            raise ValueError
        if exists(note, directory=False):
            language, current = verified_copy(folder, key, data)
            if language != lang or (with_tools and current != tool):
                raise ValueError
            tool = current
        elif with_tools or exists(folder / HELPER, directory=False):
            raise ValueError
        return "same", folder, data, tool
    return action, folder, data, tool


def apply(base, key, lang, operation):
    action, folder, data, tool = operation
    if action not in ("enable", "undo"):
        return
    if inspect(base, key, lang, action, tool is not None) != operation:
        raise ValueError
    skill, note = folder / "SKILL.md", folder / RECEIPT
    if action == "undo":
        skill.unlink()
        if tool is not None:
            (folder / HELPER).unlink()
        note.unlink()
        folder.rmdir()
        return
    folder.mkdir(mode=0o700, parents=True)
    # Publish SKILL.md last. Only clean up our own unmodified files on failure.
    files = {note: receipt(folder, key, lang, data, tool)}
    if tool is not None:
        files[folder / HELPER] = tool
    files[skill] = data
    created = []
    try:
        for path, content in files.items():
            with path.open("xb") as file:
                created.append(path)
                file.write(content)
    except OSError:
        for path in reversed(created):
            if read(path) == files[path]:
                path.unlink()
        if not any(folder.iterdir()):
            folder.rmdir()
        raise


def next_steps(args, added):
    """Only show undo for new copies. Never interpolate a user's path into shell commands."""
    ru = args.lang == "ru"
    if not added:
        if args.action == "plan":
            print("\nВыбранные навыки уже сохранены. Установка не нужна." if ru else
                  "\nAll selected files are already on disk. No installation needed.")
        return
    python = "py -3" if os.name == "nt" else "python3"
    where = "--global" if args.profile else ('--project "<путь к проекту>"' if ru else '--project "<project path>"')
    print("\nРядом с каждым новым SKILL.md — запись для отмены .codex-fit.json." if ru else
          "\nEach new SKILL.md gets a .codex-fit.json receipt for undo.")
    if not args.profile:
        print("Подставьте тот же путь к проекту." if ru else "Substitute the same project path.")
    if args.action == "plan":
        print("\nУстановить после проверки плана" if ru else "\nInstall after reviewing the plan")
        flags = " --with-tools" if args.with_tools else ""
        print(f"{python} -I -B tools/recipes.py enable --lang {args.lang} {where}{flags} {' '.join(added)}")
    print("\nОтменить установку · только новые файлы с совпадающим хешем и записью" if ru else
          "\nUndo this installation · only new files with matching hashes and receipts")
    print(f"{python} -I -B tools/recipes.py undo --lang {args.lang} {where} {' '.join(added)}")


def main():
    # Read the language before formatting --help, including --lang=ru.
    options = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    options.add_argument("--lang")
    ru = options.parse_known_args()[0].lang == "ru"
    parser = argparse.ArgumentParser(
        allow_abbrev=False,
        description="Каталог и выбор навыков Codex Fit. Без загрузок и вызовов модели." if ru else __doc__,
        epilog=("В новом чате вызовите навык по имени, например $codex-fit-analyze-logs." if ru else
                "In a new Codex chat, call a skill by name, e.g. $codex-fit-analyze-logs."))
    parser.add_argument("action", choices=("catalog", "updates", "plan", "enable", "undo"),
                        help=("catalog — каталог, updates — сверка без записи, plan — план без записи, "
                              "enable — создать, undo — отменить" if ru else
                              "catalog lists skills, updates compares local files, plan previews without writing, "
                              "enable creates files, undo removes new copies"))
    parser.add_argument("--lang", choices=("ru", "en"), required=True,
                        help="Язык навыка и отчёта" if ru else "Skill and report language")
    parser.add_argument("--profile", dest="selection_profile", choices=PROFILES,
                        help="catalog · подбор по направлению" if ru else "catalog · narrow suggestions by topic")
    parser.add_argument("--with-tools", action="store_true",
                        help=("plan, enable · добавить проверенные вами скрипты Python для logs, search, precommit"
                              if ru else "plan, enable · include Python scripts you reviewed for logs, search, precommit"))
    parser.add_argument("--diff", choices=NAMES, metavar="ID",
                        help="updates · показать отличия одного навыка" if ru else "updates · show one skill diff")
    parser.add_argument("--sha256", metavar="SHA256",
                        help=("updates --diff · исходный хеш при установке" if ru else
                              "updates --diff · original installation hash"))
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="profile", action="store_true",
                       help=("Все проекты" if ru else "All projects") + " · ~/.agents/skills/<name>/SKILL.md")
    scope.add_argument("--project", type=Path,
                       help=("Один проект" if ru else "One project") + " · <PROJECT>/.agents/skills/<name>/SKILL.md")
    parser.add_argument("recipes", metavar="ID", nargs="*", help=", ".join(NAMES))
    args = parser.parse_intermixed_args()
    scoped = args.profile or args.project is not None
    if args.with_tools and (args.action not in ("plan", "enable") or
                            any(key not in HELPER_ARGS for key in args.recipes)):
        parser.error("--with-tools доступен только в plan и enable для logs, search, precommit." if ru else
                     "Use --with-tools only with plan or enable for logs, search, precommit.")
    if (args.diff and args.action != "updates") or (args.sha256 is not None and
            (not args.diff or not re.fullmatch(r"[a-fA-F0-9]{64}", args.sha256))):
        parser.error("Используйте updates --diff ID и при необходимости --sha256 SHA256." if ru else
                     "Use updates --diff ID with optional --sha256 SHA256.")
    if args.selection_profile and args.action != "catalog":
        parser.error("--profile доступен только для catalog." if ru else "--profile is only available for catalog.")
    if args.action == "catalog":
        if scoped or args.recipes:
            parser.error("Для каталога доступны --lang и --profile." if ru else "Use only --lang and --profile with catalog.")
        try:
            print(catalog(args.lang, args.selection_profile), end="")
        except (ValueError, OSError):
            print("Проверьте файлы рецептов." if ru else "Check the recipe files.", file=sys.stderr)
            return 1
        return 0
    if not scoped:
        parser.error("Укажите --global или --project." if ru else "Specify --global or --project.")
    if args.action == "updates":
        if args.recipes:
            parser.error("Для одного навыка укажите --diff ID." if ru else "Use --diff ID for one skill.")
    elif (not args.recipes or len(set(args.recipes)) != len(args.recipes)
          or any(key not in NAMES for key in args.recipes)):
        parser.error("Укажите один или несколько разных ID навыков." if ru else "Choose one or more distinct skill IDs.")
    try:
        home = Path.home()
        base = home if args.profile else args.project.absolute()
        if not exists(base) or (not args.profile and (base == home or base == base.parent)):
            raise ValueError
        if args.action == "updates":
            return updates(base, args)
        # Reject conflicts across the whole selection before making the first edit.
        jobs = {}
        root_label = "~/" if args.profile else ("<проект>/" if ru else "<project>/")
        for key in args.recipes:
            try:
                jobs[key] = inspect(base, key, args.lang, args.action, args.with_tools)
            except (ValueError, OSError):
                print(("Проверьте навык" if ru else "Check skill"), "codex-fit-" + NAMES[key], file=sys.stderr)
                if args.with_tools:
                    print(("Проверьте исходный скрипт. Если навык уже есть, сначала сравните файлы через updates. "
                           "В существующую папку код не добавляется." if ru else
                           "Check the source script. For an existing skill, run updates to compare files first. "
                           "No code is added to existing folders."),
                          file=sys.stderr)
                raise
        if args.action == "plan":
            new = sum(item[0] == "plan" for item in jobs.values())
            print(f"План без записи · новых навыков {new} из {len(jobs)}" if ru else
                  f"Plan only, no files written · {new} of {len(jobs)} skills to add")
        print(("Все проекты" if ru else "All projects") if args.profile else
              ("Только выбранный проект" if ru else "Selected project only"))
        if args.action != "undo" and any(job[3] is not None for job in jobs.values()):
            print("Внимание! Запускайте только проверенный код из доверенного источника. "
                  "Скрипты работают с правами запустившего их процесса. Установщик их не запускает." if ru else
                  "Warning! Only run code you have reviewed from a trusted source. "
                  "Scripts inherit the caller's permissions. The installer does not run them.")
        added = []
        for number, (key, operation) in enumerate(jobs.items(), 1):
            apply(base, key, args.lang, operation)
            action, folder, data, tool = operation
            label = LABELS[action][0 if ru else 1]
            if args.action == "plan":
                body = data.decode("utf-8")
                title = body.split("\n# ", 1)[1].splitlines()[0]
                caption = f"{title} ({key})" if title.isprintable() and len(title) <= 80 else key
                print(f"\n{number}. {caption}")
                result = criterion(body, "В чат" if ru else "Return").partition(". ")[0].replace("`", "")
                if not result.isprintable() or len(result) > 140:
                    raise ValueError
                print("  Результат" if ru else "  Result", "·", result)
                label = "  " + label
            print(label, "·", root_label + (folder / "SKILL.md").relative_to(base).as_posix())
            if tool is not None:
                relative = (folder / HELPER).relative_to(base).as_posix()
                print(label, "·", root_label + relative)
                if action != "undo":
                    if args.with_tools:
                        print("  Исходник" if ru else "  Source", "·", f"tools/{key}.py")
                    print("  SHA-256 · SKILL.md ·", sha256(data).hexdigest())
                    print("  SHA-256 ·", HELPER, "·", sha256(tool).hexdigest())
                    python = "py -3" if os.name == "nt" else "python3"
                    prefix = "$HOME/" if args.profile else ""
                    print("  Из корня проекта" if ru else "  From the project root", "·",
                          f'{python} -I -B "{prefix}{relative}"{HELPER_ARGS[key]}')
            if action in ("plan", "enable"):
                added.append(key)
            if action in ("plan", "enable", "same"):
                example = EXAMPLES[key][0 if ru else 1]
                print("  Вызов в новом чате" if ru else "  In a new chat", "·", "$" + folder.name, example)
        next_steps(args, added)
    except (ValueError, OSError, RuntimeError):
        print(("Остановлено. Проверьте папку, ссылки, файлы и запись Codex Fit. Перезапись запрещена."
               if ru else "Stopped. Check the directory, links, contents and Codex Fit receipt. No overwrites."),
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
