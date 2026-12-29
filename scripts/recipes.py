"""List Codex Fit skills or plan, enable and undo selected skills. No downloads or model calls."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

SOURCE = Path(__file__).absolute().parents[1] / "recipes"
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
}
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
}
RECEIPT = ".codex-fit.json"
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


def receipt(folder, key, lang, data):
    # Bind the receipt to this location without storing the user's path.
    record = dict(format="codex-fit/recipe/1", recipe=key, lang=lang, sha256=sha256(data).hexdigest(),
                  location=sha256(os.fsencode(os.path.normcase(folder))).hexdigest())
    return (json.dumps(record, sort_keys=True) + "\n").encode()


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


def catalog(lang):
    """Render the public selection guide from local recipes, without opening a user profile."""
    if lang not in ("ru", "en"):
        raise ValueError("Invalid catalog language")
    ru = lang == "ru"
    rows = []
    for key in NAMES:
        filename = key + (".md" if ru else ".en.md")
        body = read(SOURCE / filename).decode("utf-8")
        name, _ = metadata(key, body)
        when = criterion(body, "Когда" if ru else "When")
        skip = criterion(body, "Пропустить" if ru else "Skip")
        rows.append(f"| [{key}]({filename}) | `{name}` | {when} | {skip} |")
    table = "\n".join(rows)
    if ru:
        return f"""# Навыки Codex Fit

[English](README.md) · [Установка и отмена](../docs/recipes.md)

Рецепты — инструкции для Codex. Для их сохранения не нужны дополнительные программы.
Если задачи неясны, спроси об одном частом примере и дождись ответа. Наличие Git или языка само по себе не повод предлагать навык.
Оцени обычную работу пользователя, не открывая проекты. Для каждой задачи выбери один подходящий навык. Пропусти аналоги даже с другим именем.
Предложи до трёх пунктов. Для каждого назови конкретную пользу и способ проверки. Если всё уже есть, так и скажи.
Если для конкретной задачи нужна программа, вынеси её в отдельный пункт. Укажи официальный источник, права и способ удаления.
До явного выбора ничего не меняй. Согласие на навык не разрешает установку программ.

| ID и файл | Имя навыка | Когда полезен | Когда пропустить |
|---|---|---|---|
{table}

После выбора открой ссылки в столбце ID только у выбранных навыков. Если исходник недоступен, попроси файл Markdown и остановись.
Сверь содержимое и поле `name`. Не запускай код из репозитория.
Для всех проектов сохрани исходный Markdown целиком в `~/.agents/skills/<name>/SKILL.md`, подставив имя из таблицы. Без перезаписи.
Верни путь, SHA-256 и пример вызова `$<name>` в новом чате. По просьбе об отмене удали только созданный файл с совпадающим хешем.
"""
    return f"""# Codex Fit skills

[Русский](README.ru.md) · [Install and undo](../docs/recipes.en.md)

Recipes are instructions for Codex. Saving them requires no extra software.
If tasks are unclear, ask for one recurring example and wait for the answer. Only suggest a skill when it addresses a real task, even if a related tool is installed.
Match the user's usual work without opening projects. Choose one skill per task. Skip equivalents even under another name.
Suggest up to three useful options with a reason and a way to verify each. If nothing is missing, say so.
Only suggest software for a specific need. Give each tool its own number, official source, permissions and removal steps.
Wait for an explicit choice before making changes. Approving a skill does not approve any software.

| ID and file | Skill name | When to use | Skip when |
|---|---|---|---|
{table}

After selection, open the ID links for chosen skills only. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Return the path, SHA-256 and an example of using `$<name>` in a new chat. On request, undo by removing only the new file with a matching hash.
"""


def inspect(base, key, lang, action):
    name = "codex-fit-" + NAMES[key]
    folder = base / ".agents" / "skills" / name
    skill, note = folder / "SKILL.md", folder / RECEIPT
    if action == "undo":
        if not exists(folder):
            return "absent", folder, None
        if not exists(note, directory=False):
            return "unmanaged", folder, None
        data = read(skill)
        if set(folder.iterdir()) != {skill, note} or read(note) != receipt(folder, key, lang, data):
            raise ValueError
        return action, folder, data
    data = read(SOURCE / (key + (".en.md" if lang == "en" else ".md")))
    metadata(key, data.decode("utf-8"))
    if exists(folder):
        if read(skill) != data:
            raise ValueError
        return "same", folder, data
    return action, folder, data


def apply(base, key, lang, operation):
    action, folder, data = operation
    if action not in ("enable", "undo"):
        return
    if inspect(base, key, lang, action) != operation:
        raise ValueError
    skill, note = folder / "SKILL.md", folder / RECEIPT
    if action == "undo":
        skill.unlink()
        note.unlink()
        folder.rmdir()
        return
    folder.mkdir(mode=0o700, parents=True)
    # Write the marker first. A failed transfer must not expose an untracked skill.
    with note.open("xb") as file:
        file.write(receipt(folder, key, lang, data))
    with skill.open("xb") as file:
        file.write(data)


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
        print(f"{python} -I -B scripts/recipes.py enable --lang {args.lang} {where} {' '.join(added)}")
    print("\nОтменить установку · только новые файлы с совпадающим хешем и записью" if ru else
          "\nUndo this installation · only new files with matching hashes and receipts")
    print(f"{python} -I -B scripts/recipes.py undo --lang {args.lang} {where} {' '.join(added)}")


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
    parser.add_argument("action", choices=("catalog", "plan", "enable", "undo"),
                        help=("catalog — список без доступа к профилю, plan — план без записи, "
                              "enable — создать, undo — отменить" if ru else
                              "catalog lists skills without reading the profile, plan previews without writing, "
                              "enable creates files, undo removes new copies"))
    parser.add_argument("--lang", choices=("ru", "en"), required=True,
                        help="Язык навыка" if ru else "Skill language")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="profile", action="store_true",
                       help=("Все проекты" if ru else "All projects") + " · ~/.agents/skills/<name>/SKILL.md")
    scope.add_argument("--project", type=Path,
                       help=("Один проект" if ru else "One project") + " · <PROJECT>/.agents/skills/<name>/SKILL.md")
    parser.add_argument("recipes", metavar="ID", nargs="*", help=", ".join(NAMES))
    args = parser.parse_intermixed_args()
    scoped = args.profile or args.project is not None
    if args.action == "catalog":
        if scoped or args.recipes:
            parser.error("Для каталога укажите только --lang." if ru else "Use only --lang with catalog.")
        try:
            print(catalog(args.lang), end="")
        except (ValueError, OSError):
            print("Проверьте файлы рецептов." if ru else "Check the recipe files.", file=sys.stderr)
            return 1
        return 0
    if not scoped:
        parser.error("Укажите --global или --project." if ru else "Specify --global or --project.")
    if (not 1 <= len(args.recipes) <= 3 or len(set(args.recipes)) != len(args.recipes)
            or any(key not in NAMES for key in args.recipes)):
        parser.error("Выберите от одного до трёх разных навыков." if ru else "Choose one to three different recipes.")
    try:
        home = Path.home()
        base = home if args.profile else args.project.absolute()
        if not exists(base) or (not args.profile and (base == home or base == base.parent)):
            raise ValueError
        # Reject conflicts across the whole selection before making the first edit.
        jobs = {}
        root_label = "~/" if args.profile else ("<проект>/" if ru else "<project>/")
        for key in args.recipes:
            try:
                jobs[key] = inspect(base, key, args.lang, args.action)
            except (ValueError, OSError):
                print(("Проверьте навык" if ru else "Check skill"), "codex-fit-" + NAMES[key], file=sys.stderr)
                raise
        if args.action == "plan":
            new = sum(item[0] == "plan" for item in jobs.values())
            print(f"План без записи · новых навыков {new} из {len(jobs)}" if ru else
                  f"Plan only, no files written · {new} of {len(jobs)} skills to add")
        print(("Все проекты" if ru else "All projects") if args.profile else
              ("Только выбранный проект" if ru else "Selected project only"))
        added = []
        for number, (key, operation) in enumerate(jobs.items(), 1):
            apply(base, key, args.lang, operation)
            action, folder, data = operation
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
