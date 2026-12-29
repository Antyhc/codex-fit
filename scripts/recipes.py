"""Plan, enable or undo one to three Codex Fit skills. No downloads or model calls."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import sys

SOURCE = Path(__file__).absolute().parents[1] / "recipes"
NAMES = dict(logs="analyze-logs", search="search-code", form="test-form",
             calls="find-callers", precommit="precommit")
RECEIPT = ".codex-fit.json"
LABELS = {
    "plan": ("Можно включить", "Ready to enable"),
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
    if not data.startswith(f"---\nname: {name}\ndescription: ".encode()):
        raise ValueError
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


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("plan", "enable", "undo"))
    parser.add_argument("--lang", choices=("ru", "en"), required=True)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--global", dest="profile", action="store_true", help="Current user's profile")
    scope.add_argument("--project", type=Path, help="Existing project root")
    parser.add_argument("recipes", choices=NAMES, nargs="+")
    args = parser.parse_args()
    if not 1 <= len(args.recipes) <= 3 or len(set(args.recipes)) != len(args.recipes):
        parser.error("Choose one to three different recipes.")
    ru = args.lang == "ru"
    try:
        home = Path.home()
        base = home if args.profile else args.project.absolute()
        if not exists(base) or (not args.profile and (base == home or base == base.parent)):
            raise ValueError
        # Reject conflicts across the whole selection before making the first edit.
        jobs = {key: inspect(base, key, args.lang, args.action) for key in args.recipes}
        for key, operation in jobs.items():
            apply(base, key, args.lang, operation)
            label = LABELS[operation[0]][0 if ru else 1]
            print(label, "·", ("~/" if args.profile else "./") + operation[1].relative_to(base).as_posix())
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
