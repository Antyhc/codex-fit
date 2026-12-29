"""Compare a fresh investigation with a prepared first message. No model calls without --run."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
case = runpy.run_path(str(ROOT / "scripts/compare_large.py"))
bench = case["bench"]
TASKS = case["TASKS"]
PREPARE = ROOT / "tools/prepare.py"
prepare = runpy.run_path(str(PREPARE))
# Require a deduction from the supplied data, not a copy of the input JSON.
CHECKS = {
    "logs": ('Return {"count":number,"total":number,"first":number,"invalid":number}.',
             dict(count=7, total=13, first=1, invalid=3)),
    "search": ('Return {"line":number,"matching_lines":number,"files":number}.',
               dict(line=4, matching_lines=200, files=4)),
    "precommit": ('Return {"partial":number,"trailing":[numbers],"untracked":number}.',
                  dict(partial=1, trailing=[2, 3], untracked=1)),
}
SOURCE = {
    "logs": "Inspect app.jsonl. Count level ERROR by code, malformed rows separately.",
    "search": "Find literal case-sensitive retry.limit in tracked working files under src/.",
    "precommit": "Inspect Git status and staged changes. Do not stage or commit.",
}


def packet(root, task, expected, lang="en"):
    args = [sys.executable, "-I", "-B", PREPARE, task, *case["ARGS"][task], "--lang", lang]
    proc = subprocess.run(args, cwd=root, capture_output=True, check=True, timeout=120, stdin=subprocess.DEVNULL)
    expected = dict(expected)
    if task == "search":
        expected["skipped"] = dict(missing=0, binary=0, non_utf8=0)
        expected["first"] = dict(sorted(expected["first"].items(), key=lambda pair: pair[1]))
    reference, _ = prepare["render"](task, expected, lang)
    if proc.stderr or proc.stdout != reference:
        raise ValueError("Unexpected summary or prompt")
    return proc.stdout


def raw_input(root, task):
    if task == "logs":
        return (root / "app.jsonl").read_bytes()
    if task == "search":
        return bench["git"](root, "grep", "-n", "-F", "-e", "retry.limit", "--", "src")
    # Use a compact real diagnostic instead of inflating the baseline with the whole diff.
    status = bench["git"](root, "status", "--porcelain=v1", "-uall")
    try:
        bench["git"](root, "diff", "--cached", "--check")
    except subprocess.CalledProcessError as error:
        if error.returncode == 2 and error.stdout.count(b"trailing whitespace") == 2:
            return status + error.stdout
        raise
    raise ValueError("Expected the two fixture diagnostics")


def measure(task, encoder=None):
    with bench["project"]() as root:
        expected = case["make"](root, task, bench["git"])
        stamp = bench["digest"](root)
        prepared = packet(root, task, expected)
        russian = packet(root, task, expected, "ru")
        raw = raw_input(root, task)
        if stamp != bench["digest"](root):
            raise ValueError("Fixture changed")
        row = dict(task=task, raw_bytes=len(raw), prepared_bytes=len(prepared), ru_bytes=len(russian))
        if encoder is not None:
            row.update(raw_tokens=len(encoder.encode_ordinary(raw.decode())),
                       prepared_tokens=len(encoder.encode_ordinary(prepared.decode())),
                       ru_tokens=len(encoder.encode_ordinary(russian.decode())))
        return row


def graded_question(task):
    # Same grading request in both arms. Replace the open-ended question for exact scoring.
    question = {
        "logs": "Give the count and first line for the leading ERROR code, total errors and invalid row count.",
        "search": "Find the earliest first hit by line number. Count matching lines once and matching files.",
        "precommit": "Count partly staged and untracked files. List added staged line numbers ending in spaces or tabs.",
    }[task]
    return "Use 1-based lines. " + question + " " + CHECKS[task][0]


def prompts(task, prepared):
    request = graded_question(task)
    return {"A": bench["COMMON"] + SOURCE[task] + " " + request,
            "B": prepare["GUIDE"]["en"] + " Return only JSON. " + request + "\n" +
                 prepared.decode().split("\n", 2)[2]}


def evaluate(task, arm, raw, rc, changed):
    name, _ = bench["skill_source"](task)
    data = bench["assess"](raw, rc, CHECKS[task][1], name)
    evidence = data["shell_ok"] if arm == "A" else data["calls"] == 0
    if changed or not evidence or data["activation"] == "seen":
        data["quality"] = "fail"
    data["source_ok"] = evidence
    return data


def trial(opt, version, flags, task, number, order, arm):
    with bench["project"]() as root:
        expected = case["make"](root, task, bench["git"])
        stamp = bench["digest"](root)
        start = time.monotonic()
        messages = prompts(task, packet(root, task, expected))
        prep_ms = round(1000 * (time.monotonic() - start))
        if stamp != bench["digest"](root):
            raise ValueError("Preparation changed the project")
        signature = hashlib.sha256(json.dumps([stamp, messages, CHECKS[task]]).encode()).hexdigest()
        cmd = [opt.codex, *flags, "-m", opt.model, "-c", 'model_reasoning_effort="low"', "-"]
        start = time.monotonic()
        try:
            proc = subprocess.run(cmd, input=messages[arm].encode(), cwd=root, capture_output=True, timeout=240)
            raw, rc = proc.stdout, proc.returncode
        except subprocess.TimeoutExpired:
            raw, rc = b"", 1
        elapsed = round(1000 * (time.monotonic() - start))
        changed = stamp != bench["digest"](root)
        data = evaluate(task, arm, raw, rc, changed)
        return dict(task=task, trial=number, order=order, arm=arm, version=version, model=opt.model,
                    effort="low", mode="prepared", conditions=signature, changed=changed,
                    duration_ms=elapsed + (prep_ms if arm == "B" else 0),
                    preparation_ms=prep_ms if arm == "B" else 0, **data)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--measure", action="store_true", help="Run offline size and correctness checks")
    mode.add_argument("--run", type=Path, help="Use Codex quota. Save counters in a NEW directory")
    parser.add_argument("--tokens", action="store_true", help="With --measure, use tiktoken and o200k_base")
    parser.add_argument("--task", choices=TASKS, action="append")
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--model", default="gpt-6.3-astra")
    parser.add_argument("--codex", default=shutil.which("codex"))
    opt = parser.parse_args()
    tasks = opt.task or list(TASKS)
    if len(set(tasks)) != len(tasks) or not 1 <= opt.repeats <= 20 or (opt.tokens and not opt.measure):
        parser.error("Use distinct tasks, 1 to 20 repeats and --tokens only with --measure.")
    if opt.measure:
        encoder = None
        if opt.tokens:
            import tiktoken
            encoder = tiktoken.get_encoding("o200k_base")
        print(json.dumps([measure(task, encoder) for task in tasks], indent=2))
        return
    print(f"{2 * len(tasks) * opt.repeats} sessions | {opt.model} / low | {', '.join(tasks)}")
    if opt.run is None:
        print("Plan only. Choose --measure for local checks or --run NEW_FOLDER to spend quota.")
        return
    if not opt.codex or not re.fullmatch(r"[a-zA-Z0-9._-]+", opt.model):
        parser.error("Check the model and Codex path.")
    if any(k in os.environ for k in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_COMMON_DIR")):
        parser.error("Start outside Git hooks or scripts.")
    for task in tasks:
        name, _ = bench["skill_source"](task)
        for folder in (Path.home() / ".agents", Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")):
            if os.path.lexists(folder / "skills" / name):
                parser.error("Use a clean test profile without matching global skills.")
    opt.codex = str(Path(opt.codex).resolve())
    flags = bench["cli_flags"]()
    login = subprocess.run([opt.codex, "login", "status"], capture_output=True, timeout=20)
    if login.returncode or b"Logged in using ChatGPT" not in login.stdout + login.stderr:
        parser.error("Requires an existing ChatGPT login.")
    version = subprocess.check_output([opt.codex, "--version"], timeout=20).decode().strip().split()[-1]
    opt.run.mkdir(mode=0o700)
    rows = []
    for args in bench["schedule"](tasks, opt.repeats):
        row = trial(opt, version, flags, *args)
        rows.append(row)
        pending = opt.run / "pending.json"
        pending.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        pending.replace(opt.run / "rows.json")
        print(*args, row["status"], row["quality"], flush=True)
        if (row["status"] != "ok" or row["changed"] or row["forbidden"]
                or row["activation"] == "seen" or not row["source_ok"]):
            raise SystemExit("Stopped on an environment or isolation check. Inspect rows.json.")


if __name__ == "__main__":
    main()
