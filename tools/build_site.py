"""Copy the verified offline builder into a new, otherwise empty site directory."""
import argparse
import re
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def check_commands(page):
    """The public ZIP does not contain optional legacy command wrappers."""
    if re.search(r"\bscripts[/\\]", page):
        raise ValueError("Replace legacy scripts/ paths with tools/ before publishing.")
    commands = set(re.findall(r"\btools/[\w.-]+\.(?:py|cjs|cmd)\b", page))
    if not {"tools/recipes.py", "tools/snapshot.py"} <= commands:
        raise ValueError("The update and snapshot commands must be present.")
    if any(not (ROOT / path).is_file() for path in commands):
        raise ValueError("A command refers to a file missing from the release.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("destination", type=Path, help="A new folder for the static page")
    args = parser.parse_args()
    source = ROOT / "Codex-Fit.html"
    raw = source.read_bytes()
    try:
        check_commands(raw.decode("utf-8"))
    except ValueError as exc:
        parser.error(str(exc))
    subprocess.run([sys.executable, "-I", "-B", ROOT / "tools/sync_prompts.py", "--check"], check=True)
    if source.read_bytes() != raw:
        parser.error("The builder changed during verification. Try again.")
    try:
        args.destination.mkdir()
        with (args.destination / "index.html").open("xb") as target:
            target.write(raw)
    except OSError:
        parser.error("Use a new folder under an existing writable directory.")
    print("index.html is ready. Nothing has been published.")


if __name__ == "__main__":
    main()
