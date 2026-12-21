"""Update the offline builder from the two standalone Markdown prompts."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "Codex-Fit.html"


def render(text):
    version = None
    for name, file in (("base", "START.md"), ("englishBase", "START.en.md")):
        guide = (ROOT / file).read_text(encoding="utf-8")
        heading = re.match(r"# Codex Fit (v[0-9]+\.[0-9]+\.[0-9]+) ", guide)
        if not heading or (version is not None and version != heading.group(1)):
            raise ValueError(f"{file}: expected matching Codex Fit vX.Y.Z in both headings.")
        version = heading.group(1)
        payload = json.dumps(guide, ensure_ascii=False).replace("<", r"\u003c")
        payload = payload.replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
        text, count = re.subn(rf"^const {name} = .*;$", lambda _: f"const {name} = {payload};",
                              text, flags=re.MULTILINE)
        if count != 1:
            raise ValueError(f"Expected one embedded prompt for {name}, found {count}.")
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on drift without writing.")
    args = parser.parse_args()
    original = PAGE.read_text(encoding="utf-8")
    updated = render(original)
    if original == updated:
        print("Both embedded prompts match.")
    elif args.check:
        raise SystemExit("Embedded prompts are stale. Run scripts/sync_prompts.py.")
    else:
        PAGE.write_text(updated, encoding="utf-8", newline="\n")
        print("Updated the two embedded prompts.")


if __name__ == "__main__":
    main()
