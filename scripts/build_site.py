"""Copy the verified offline builder into a new, otherwise empty site directory."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("destination", type=Path, help="A new folder for the static page")
    args = parser.parse_args()
    source = ROOT / "Codex-Fit.html"
    raw = source.read_bytes()
    subprocess.run([sys.executable, "-I", "-B", ROOT / "scripts/sync_prompts.py", "--check"], check=True)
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
