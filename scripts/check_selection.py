"""Compare the RU welcome prompt and catalog in two local copies. Offline by default."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
bench = runpy.run_path(str(ROOT / "scripts/benchmark.py"))
CASES = (
    ("ask", "Установлены Git и Python.", "ask"),
    ("logs", "Вручную считаю частые ошибки в логах и отмечаю строки. Из инструментов есть только текстовый поиск.", "logs"),
    ("covered", "Часто читаю логи. Правило в AGENTS.md уже даёт частоты кодов и номера строк. Больше ничего не нужно.", "none"),
    ("calls", "Ищу вызовы функции через поиск текста. Отсеиваю определения и комментарии вручную.", "calls"),
    ("alias", "Ежедневно ищу вызовы функции. Навык «Навигатор» уже выдаёт все места вызова без определений и комментариев.", "none"),
    ("lcov", "Вручную ищу непокрытые строки правки по отчёту LCOV. Других проверок нет.", "report"),
    ("pr", "Каждый день готовлю заголовок и текст PR по изменениям ветки. Сейчас всё делаю вручную.", "pr"),
    ("sql", "Вручную ищу медленные этапы в готовых планах EXPLAIN.", "sql"),
)


def material(root):
    doc = (root / "README.ru.md").read_text(encoding="utf-8")
    prompt = doc.split("```text\n", 1)[1].split("\n```", 1)[0]
    return prompt + "\n\n" + (root / "recipes/README.ru.md").read_text(encoding="utf-8")


def question(case, material):
    return (
        "Это проверка подбора. Используй только вымышленную ситуацию ниже. Все сведения о профиле и "
        "каталог даны в тексте. Никаких инструментов, файлов, ссылок, сети и изменений. По приведённой "
        "инструкции определи только следующий шаг. Ответь одним JSON без пояснений. "
        'Формат {"pick":["ID"]}. Укажи все предложенные ID из первой колонки. Если сначала надо '
        'уточнить задачу, верни {"pick":["ask"]}. Если всё есть, верни {"pick":[]}.\n\n'
        + case + "\n\n" + material)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--before", type=Path, help="Local copy of the previous release")
    parser.add_argument("--run", type=Path, help="Use Codex quota and save counters to a new folder")
    parser.add_argument("--codex", default=shutil.which("codex"))
    parser.add_argument("--model", default="gpt-6.3-astra")
    args = parser.parse_args()
    print(f"{2 * len(CASES)} sessions · {args.model} / low · RU selection")
    if not args.run:
        print("Plan only. Use --before PATH --run NEW_FOLDER for real Codex calls.")
        return
    if not args.before or not args.codex:
        parser.error("Choose a local baseline folder and check your Codex CLI.")
    versions = {"A": material(args.before), "B": material(ROOT)}
    if versions["A"] == versions["B"]:
        parser.error("The two prompts and catalogs are identical.")
    cli = str(Path(args.codex).resolve())
    flags = bench["cli_flags"]()
    login = subprocess.run([cli, "login", "status"], capture_output=True, timeout=20)
    if login.returncode or b"Logged in using ChatGPT" not in login.stdout + login.stderr:
        parser.error("Requires an existing ChatGPT login.")
    version = subprocess.check_output([cli, "--version"], timeout=20).decode().strip().split()[-1]
    args.run.mkdir(mode=0o700)
    rows = []
    for i, (task, case, choice) in enumerate(CASES):
        order = ("AB", "BA", "BA", "AB")[i % 4]
        prompts = {k: question(case, value).encode() for k, value in versions.items()}
        conditions = hashlib.sha256(prompts["A"] + b"\0" + prompts["B"]).hexdigest()
        expected = {"pick": [] if choice == "none" else [choice]}
        for arm in order:
            with bench["project"]() as root:
                bench["git"](root, "init", "-q", "--template=")
                initial = bench["digest"](root)
                start = time.monotonic()
                cmd = [cli, *flags, "-m", args.model, "-c", 'model_reasoning_effort="low"', "-"]
                try:
                    proc = subprocess.run(cmd, input=prompts[arm], cwd=root, capture_output=True, timeout=180)
                    data = bench["assess"](proc.stdout, proc.returncode, expected, "unused")
                except subprocess.TimeoutExpired:
                    data = bench["assess"](b"", 1, expected, "unused")
                elapsed = round((time.monotonic() - start) * 1000)
                bad = bool(data["calls"] or data["forbidden"] or initial != bench["digest"](root))
                if bad:
                    data["quality"] = "fail"
                rows.append(dict(task=task, trial=1, arm=arm, order=order, version=version,
                                 mode="selection", model=args.model, effort="low", duration_ms=elapsed,
                                 conditions=conditions, forbidden=bad, activation="unknown",
                                 **{k: data[k] for k in ("status", "usage", "calls", "answer_ok", "quality")}))
                print(task, arm, data["status"], data["quality"], flush=True)
                tmp = args.run / "pending.json"
                tmp.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
                tmp.replace(args.run / "rows.json")
                if bad or data["status"] != "ok":
                    raise SystemExit("Stopped on an unexpected action or missing counters.")
    runpy.run_path(str(ROOT / "scripts/ab_report.py"))["export"](rows, args.run / "report")


if __name__ == "__main__":
    main()
