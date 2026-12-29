"""Paired Codex Fit 2.0 runs with synthetic fixtures and a process-only prompt hook."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
compare = runpy.run_path(str(ROOT / "scripts/compare_prepared.py"))
fit = runpy.run_path(str(ROOT / "tools/fit.py"))
case = compare["case"]
bench = compare["bench"]
TASKS = compare["TASKS"]


def reviewed_settings(root):
    # The unattended opt-in is only for a clean test machine with reviewed sources.
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    system = (Path(os.environ["ProgramData"]) / "OpenAI/Codex" if os.name == "nt" else Path("/etc/codex"))
    sources = (home / "hooks.json", system / "hooks.json", system / "config.toml", system / "requirements.toml")
    if any(os.path.lexists(p) for p in sources) or any(
            os.path.lexists(p / ".codex") for p in (root, *root.parents) if p != Path.home()):
        raise ValueError("Unexpected configuration. Use an isolated test environment.")
    definition = fit["definition"](root, fit["fingerprint"]())
    handler = definition["hooks"]["UserPromptSubmit"][0]["hooks"][0]
    return ('hooks.UserPromptSubmit=[{hooks=[{type="command",command='
            + json.dumps(handler["command"], ensure_ascii=False) + ',timeout=90}]}]')


def prompts(task):
    request = compare["graded_question"](task)
    command = " ".join(["fit", task, *case["ARGS"][task]])
    return {"A": bench["COMMON"] + compare["SOURCE"][task] + " " + request,
            "B": command + "\nReturn only JSON. " + request}


def trial(opt, version, flags, task, number, order, arm):
    with bench["project"]() as root:
        case["make"](root, task, bench["git"])
        stamp = bench["digest"](root)
        messages = prompts(task)
        pin = fit["fingerprint"]()
        signature = hashlib.sha256(json.dumps([stamp, messages, pin, compare["CHECKS"][task]]).encode()).hexdigest()
        cmd = [opt.codex, *flags, "-m", opt.model, "-c", 'model_reasoning_effort="low"']
        if arm == "B":
            cmd.extend(["--dangerously-bypass-hook-trust", "-c", reviewed_settings(root)])
        start = time.monotonic()
        try:
            proc = subprocess.run([*cmd, "-"], input=messages[arm].encode(), cwd=root, capture_output=True, timeout=240)
            events, rc = proc.stdout, proc.returncode
        except subprocess.TimeoutExpired:
            events, rc = b"", 1
        elapsed = round(1000 * (time.monotonic() - start))
        changed = stamp != bench["digest"](root) or fit["fingerprint"]() != pin
        data = compare["evaluate"](task, arm, events, rc, changed)
        return dict(task=task, trial=number, arm=arm, order=order, version=version, model=opt.model,
                    effort="low", mode="prompt_hook", conditions=signature, changed=changed,
                    duration_ms=elapsed, **data)



def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--task", action="append", choices=TASKS)
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--codex", default=shutil.which("codex"))
    parser.add_argument("--model", default="gpt-6.3-astra")
    parser.add_argument("--run", type=Path, help="Spend quota and write counters to a NEW directory")
    parser.add_argument("--reviewed-test-hook", action="store_true",
                        help="Allow the reviewed hook for synthetic B processes without saved trust")
    opt = parser.parse_args()
    tasks = opt.task or list(TASKS)
    if len(set(tasks)) != len(tasks) or not 1 <= opt.repeats <= 10:
        parser.error("Choose distinct tasks and 1 to 10 repeats.")
    if not opt.run:
        print(f"Plan only. {2 * opt.repeats * len(tasks)} sessions. No Codex calls.")
        return
    if not opt.reviewed_test_hook or not opt.codex or not re.fullmatch(r"[a-zA-Z0-9._-]+", opt.model):
        parser.error("Review tools/fit.py and the hook sources first. Check Codex and model.")
    if any(k in os.environ for k in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_COMMON_DIR")):
        parser.error("Start outside Git hooks or scripts.")
    with bench["project"]() as root:
        reviewed_settings(root)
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
        print(*args, row["status"], row["quality"], row["source_ok"], flush=True)
        if row["changed"] or row["forbidden"] or row["status"] != "ok" or not row["source_ok"]:
            raise SystemExit("Stopped on an environment or evidence check. Inspect rows.json.")


if __name__ == "__main__":
    main()
