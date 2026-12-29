"""Opt-in local Codex debug check. Keep only booleans. Never call a model or edit the profile."""
import argparse
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
bench = runpy.run_path(str(ROOT / "scripts/benchmark.py"))


def probe(cli, task, env):
    name, body = bench["skill_source"](task)
    description = body.decode().splitlines()[2].removeprefix("description: ")
    checks = {}
    with bench["project"]() as root:
        bench["git"](root, "init", "--template=", "-q")
        target = root / ".agents" / "skills" / name
        target.mkdir(parents=True)
        for label, flags in (("absent", []), ("default", []),
                             ("included", ["-c", "features.omit_skill_descriptions=false"])):
            if label == "default":
                (target / "SKILL.md").write_bytes(body)
            result = subprocess.run([cli, "debug", "prompt-input", *flags], env=env, cwd=root,
                                    stdin=subprocess.DEVNULL, capture_output=True, timeout=40)
            if result.returncode:
                raise ValueError("Check CLI support for debug prompt-input")
            text = json.dumps(json.loads(result.stdout), ensure_ascii=False)
            checks[label] = {"name": name in text, "description": description in text}
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="store_true", help="Run Codex debug in temporary projects")
    parser.add_argument("--codex", default=shutil.which("codex"))
    args = parser.parse_args()
    if not args.check:
        print("Plan only. Use --check to inspect the initial skill list without model calls.")
        return
    if not args.codex:
        parser.error("Provide a Codex executable")
    cli = str(Path(args.codex).resolve())
    with tempfile.TemporaryDirectory(prefix="fit-discovery-") as home:
        env = dict(os.environ, CODEX_HOME=home, HOME=home, USERPROFILE=home)
        try:
            print(json.dumps({task: probe(cli, task, env) for task in bench["TASKS"]}, indent=2))
        except (ValueError, OSError, subprocess.SubprocessError):
            parser.error("Unable to confirm skill visibility with this CLI. No prompt text saved.")


if __name__ == "__main__":
    main()
