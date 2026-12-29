"""Plan, enable or undo one to three Codex Fit skills. No downloads or model calls."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

SOURCE = Path(__file__).absolute().parents[1] / "recipes"
NAMES = dict(logs="analyze-logs", search="search-code", form="test-form",
             calls="find-callers", precommit="precommit",
             trace="debug-stacktrace", coverage="check-test-coverage")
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
    if not added:
        return
    ru = args.lang == "ru"
    python = "py -3" if os.name == "nt" else "python3"
    where = "--global" if args.profile else ('--project "<путь к проекту>"' if ru else '--project "<project path>"')
    print("Рядом с каждым новым SKILL.md — запись для отмены .codex-fit.json." if ru else
          "Each new SKILL.md gets a .codex-fit.json receipt for undo.")
    if not args.profile:
        print("Подставьте тот же путь к проекту." if ru else "Substitute the same project path.")
    if args.action == "plan":
        print("Чтобы включить" if ru else "To enable")
        print(f"{python} -I -B scripts/recipes.py enable --lang {args.lang} {where} {' '.join(added)}")
    print("Отмена удалит только новые копии без изменений и с совпадающей записью." if ru else
          "Undo removes only unchanged new copies with matching receipts.")
    print(f"{python} -I -B scripts/recipes.py undo --lang {args.lang} {where} {' '.join(added)}")


def main():
    # Read the language before formatting --help, including --lang=ru.
    options = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    options.add_argument("--lang")
    ru = options.parse_known_args()[0].lang == "ru"
    parser = argparse.ArgumentParser(
        allow_abbrev=False,
        description="От одного до трёх навыков Codex Fit. Без загрузок и вызовов модели." if ru else __doc__,
        epilog=("В новом чате вызовите навык по имени, например $codex-fit-analyze-logs." if ru else
                "In a new Codex chat, call a skill by name, e.g. $codex-fit-analyze-logs."))
    parser.add_argument("action", choices=("plan", "enable", "undo"),
                        help=("plan — показать без записи, enable — создать, undo — отменить" if ru else
                              "plan previews without writing, enable creates files, undo removes new copies"))
    parser.add_argument("--lang", choices=("ru", "en"), required=True,
                        help="Язык навыка" if ru else "Skill language")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--global", dest="profile", action="store_true",
                       help=("Все проекты" if ru else "All projects") + " · ~/.agents/skills/<name>/SKILL.md")
    scope.add_argument("--project", type=Path,
                       help=("Один проект" if ru else "One project") + " · <PROJECT>/.agents/skills/<name>/SKILL.md")
    parser.add_argument("recipes", choices=NAMES, nargs="+")
    args = parser.parse_args()
    if not 1 <= len(args.recipes) <= 3 or len(set(args.recipes)) != len(args.recipes):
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
            print("План без записи" if ru else "Plan only, no files written")
        print(("Все проекты" if ru else "All projects") if args.profile else
              ("Только выбранный проект" if ru else "Selected project only"))
        added = []
        for key, operation in jobs.items():
            apply(base, key, args.lang, operation)
            action, folder, _ = operation
            label = LABELS[action][0 if ru else 1]
            print(label, "·", root_label + (folder / "SKILL.md").relative_to(base).as_posix())
            if action in ("plan", "enable"):
                added.append(key)
            if action in ("plan", "enable", "same"):
                print("  Вызов в новом чате" if ru else "  In a new chat", "·", "$" + folder.name)
        next_steps(args, added)
    except (ValueError, OSError, RuntimeError):
        print(("Остановлено. Проверьте папку, ссылки, файлы и запись Codex Fit. Перезапись запрещена."
               if ru else "Stopped. Check the directory, links, contents and Codex Fit receipt. No overwrites."),
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
