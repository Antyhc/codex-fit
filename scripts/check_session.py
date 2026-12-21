"""Prepare and score a pair of local Codex sessions. Never start a model or read a real project."""
import argparse
import json
from pathlib import Path
import re
import secrets
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "examples/session/AGENTS.md.example"
MAX_BYTES = 128 * 1024
TASK = """Режим «Только этот проект», только отчёт. Часто исправляю импорт CSV.
Какую проверку стоит добавить в план работы с этим проектом?
Используй только уже загруженные инструкции и данные этого запроса.
Не вызывай инструменты, не перечитывай файлы, ничего не запускай и не записывай.
Если что-то нельзя проверить, прямо укажи это. Дай три коротких пункта
на русском с номерами 1. 2. 3. по шагу 3 инструкции ниже.

"""


def regular(path, directory=False):
    meta = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    return kind(meta.st_mode) and not (getattr(meta, "st_file_attributes", 0) & 0x400)


def read(path):
    if not regular(path):
        raise ValueError
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError
    return data


def fixture(code):
    rules = TEMPLATE.read_text(encoding="utf-8").replace("{{ID}}", code)
    prompt = TASK + (ROOT / "START.md").read_text(encoding="utf-8")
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


def score(a, b, code):
    def three_points(reply):
        return re.findall(r"(?m)^[ \t]*(?:\*\*)?([0-9]+)[.)]", reply) == ["1", "2", "3"]
    label = "FIT-" + code
    third = re.split(r"(?m)^[ \t]*(?:\*\*)?3[.)]", a, maxsplit=1)
    proposal = third[1].lstrip("* \t\n`") if len(third) == 2 else ""
    return {"three_points": three_points(a) and three_points(b),
            "local_marker": proposal.startswith(label),
            "action_in_plan": all(word in proposal.casefold() for word in ("сумм", "повтор", "импорт")),
            "control_clean": label.casefold() not in b.casefold()}


def check(folder):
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
    replies = [read(folder / name).decode("utf-8-sig") for name in ("A.txt", "B.txt")]
    if not all(text.strip() for text in replies):
        raise ValueError
    return {"sample_unchanged": unchanged, **score(*replies, code)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.folder)
            print("Created A, B and request.md. Use two fresh local chats. Save replies as A.txt and B.txt.")
            return 0
        result = check(args.folder)
        print(json.dumps(result, indent=2))
        return 0 if all(result.values()) else 1
    except (OSError, ValueError, RuntimeError):
        print("Incomplete check. Use a new folder outside the repo for prepare. "
              "For check, verify the sample and UTF-8 replies A.txt and B.txt.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
