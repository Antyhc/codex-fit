"""Run one reviewed local tool in a disposable project. No Codex, profile or downloads."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
case = runpy.run_path(str(ROOT / "scripts/compare_large.py"))


def measure(task):
    bench = case["bench"]
    with bench["project"]() as root:
        expected = case["make"](root, task, bench["git"])
        snapshot = bench["digest"](root)
        args = [sys.executable, "-I", "-B", ROOT / "tools" / (task + ".py"), *case["ARGS"][task]]
        start = time.monotonic()
        result = subprocess.run(args, cwd=root, capture_output=True, timeout=120, stdin=subprocess.DEVNULL)
        elapsed = round(1000 * (time.monotonic() - start))
        if (result.returncode or not bench["grade"](result.stdout, expected)
                or snapshot != bench["digest"](root)):
            raise ValueError("Unexpected result or modified project")
        return {"task": task, "ms": elapsed, "bytes": len(result.stdout.rstrip(b"\r\n")),
                "answer": json.loads(result.stdout)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("task", choices=case["TASKS"])
    print(json.dumps(measure(parser.parse_args().task), indent=2))
