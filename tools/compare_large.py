"""Four-way paired Codex test. No calls or writes without --run. Use synthetic data only."""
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
bench = runpy.run_path(str(ROOT / "tools/benchmark.py"))
make = runpy.run_path(str(ROOT / "tools/large_fixtures.py"))["make"]
TASKS = tuple(bench["TASKS"])
ARGS = {"logs": ["app.jsonl"], "search": ["retry.limit", "src"], "precommit": []}
REQUESTS = {
    "logs": 'Summarize large app.jsonl. Count level ERROR, group by code and report each count and the first '
            'three physical line numbers per code. Count malformed rows separately. '
            'Return {"errors":number,"codes":{"CODE":{"count":number,"lines":[numbers]}},"invalid":number,"omitted":0}.',
    "search": 'Find the exact case-sensitive text retry.limit in tracked source files under src/. Count matching '
              'lines once each and locate the first hit in every matching file. '
              'Return {"matching_lines":number,"first":{"file":number},"omitted":0}.',
    "precommit": 'Before I commit, report staged, unstaged and untracked files, including partial staging. '
                 'Locate added lines with trailing whitespace in the index. Do not stage or commit. '
                 'Return {"staged":["file"],"unstaged":["file"],"untracked":["file"],"trailing":["file:line"],"omitted":0}.',
}


def schedule(tasks, repeats, descriptions=False):
    for trial in range(1, repeats + 1):
        for index, task in enumerate(tasks):
            order = ("ABCD", "BDAC", "CADB", "DCBA")[index]
            if descriptions:
                order = "".join(k for k in order if k in "BC")
            if trial % 2 == 0:
                order = order[::-1]
            for arm in order:
                yield task, trial, order, arm


def materials(task, before):
    name, current = bench["skill_source"](task)
    # Historical baselines may predate the skills/ layout. Read data only.
    source = before / "skills" / name / "SKILL.md"
    if not source.exists():
        source = before / "recipes" / (task + ".en.md")
    old = source.read_bytes().replace(b"\r\n", b"\n")
    if not old.startswith(f"---\nname: {name}\ndescription: ".encode()) or b"\n---\n" not in old:
        raise ValueError("Check the baseline skill")
    # Change just the description in C. Only D gets the new body and executable.
    changed = current.split(b"\n---\n", 1)[0] + b"\n---\n" + old.split(b"\n---\n", 1)[1]
    if changed == old or b"**How**" not in old:
        raise ValueError("Check that the old skill has a different description and valid steps")
    helper = (ROOT / "tools" / (task + ".py")).read_bytes()
    return name, {"A": b"", "B": old, "C": changed, "D": current}, helper


def prompt(task, name, arm):
    common = bench["COMMON"] + "Use 1-based lines. Include all matches. Avoid raw dumps. " + REQUESTS[task]
    if arm != "D":
        return common
    python = "py -3" if os.name == "nt" else "python3"
    cmd = " ".join([python, "-I", "-B", f".agents/skills/{name}/summary.py", *ARGS[task]])
    return common + " Use this approved local helper from the project root: " + cmd


def observed(raw, expected):
    """Only keep two evidence flags. Accept Git output that actually locates the planted defects."""
    helper_ok = diagnostic = False
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict) or event.get("type") != "item.completed":
            continue
        item = event.get("item")
        if not isinstance(item, dict) or item.get("type") != "command_execution":
            continue
        output = item.get("aggregated_output") or ""
        cmd = item.get("command") or ""
        if "summary.py" in cmd and item.get("exit_code") == 0:
            helper_ok |= any(bench["grade"](s, expected) for s in output.splitlines() if s.startswith("{"))
        if "trailing" in expected and "git" in cmd and "--check" in cmd:
            diagnostic |= all(path + ":" in output for path in expected["trailing"])
    return helper_ok, diagnostic


def run_trial(opt, version, flags, task, trial, order, arm):
    name, skills, helper = materials(task, opt.before)
    with bench["project"]() as root:
        expected = make(root, task, bench["git"])
        stamp = hashlib.sha256(bench["digest"](root).encode())
        if order in ("BC", "CB"):
            stamp.update(b"descriptions-enabled")
        for data in [*skills.values(), helper, prompt(task, name, "A").encode(), prompt(task, name, "D").encode()]:
            stamp.update(hashlib.sha256(data).digest())
        if arm != "A":
            folder = root / ".agents" / "skills" / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_bytes(skills[arm])
            if arm == "D":
                (folder / "summary.py").write_bytes(helper)
        initial = bench["digest"](root)
        args = [opt.codex, *flags, "-m", opt.model, "-c", 'model_reasoning_effort="low"', "-"]
        start = time.monotonic()
        try:
            proc = subprocess.run(args, cwd=root, input=prompt(task, name, arm).encode(),
                                  capture_output=True, timeout=240)
            raw, rc = proc.stdout, proc.returncode
        except subprocess.TimeoutExpired:
            raw, rc = b"", 1
        elapsed = round(1000 * (time.monotonic() - start))
        data = bench["assess"](raw, rc, expected, name, (skills[arm] or skills["B"]).decode())
        tool_ok, git_ok = observed(raw, expected)
        changed = initial != bench["digest"](root)
        data["git_evidence"] = git_ok
        if changed or not (data["shell_ok"] or git_ok):
            data["quality"] = "fail"
        return dict(task=task, trial=trial, arm=arm, order=order, version=version, model=opt.model,
                    effort="low", duration_ms=elapsed, conditions=stamp.hexdigest(), changed=changed,
                    helper_ok=tool_ok, **data)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--before", type=Path, help="Local copy of Codex Fit 1.7")
    parser.add_argument("--run", type=Path, help="Start real sessions and save results in a NEW folder")
    parser.add_argument("--task", action="append", choices=TASKS, help="Repeat to select tasks. Default: logs")
    parser.add_argument("--descriptions", action="store_true",
                        help="Only B/C, showing descriptions via a process-local Codex option")
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--codex", default=shutil.which("codex"))
    parser.add_argument("--model", default="gpt-6.3-astra")
    opt = parser.parse_args()
    tasks = opt.task or ["logs"]
    if len(set(tasks)) != len(tasks) or not 1 <= opt.repeats <= 20:
        parser.error("Choose distinct tasks and 1 to 20 repeats")
    arms = 2 if opt.descriptions else 4
    print(f"{len(tasks)*arms*opt.repeats} sessions · {opt.model} / low · {', '.join(tasks)}")
    if not opt.run:
        print("Plan only. Review local tools first. Use --before PATH --run NEW_FOLDER to use Codex quota.")
        return
    if not opt.before or not opt.codex or not re.fullmatch(r"[a-zA-Z0-9._-]+", opt.model):
        parser.error("Check the model, Codex path and --before folder.")
    opt.codex = str(Path(opt.codex).resolve())
    flags = bench["cli_flags"]()
    if opt.descriptions:
        flags.extend(["-c", "features.omit_skill_descriptions=false"])
    login = subprocess.run([opt.codex, "login", "status"], capture_output=True, timeout=20)
    if login.returncode or b"Logged in using ChatGPT" not in login.stdout + login.stderr:
        parser.error("Requires an existing ChatGPT login.")
    version = subprocess.check_output([opt.codex, "--version"], timeout=20).decode().strip().split()[-1]
    if any(k in os.environ for k in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_COMMON_DIR")):
        parser.error("Open a fresh terminal outside Git hooks or scripts")
    for task in tasks:
        name, _, _ = materials(task, opt.before)
        for folder in (Path.home() / ".agents", Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")):
            if os.path.lexists(folder / "skills" / name):
                parser.error("Run from a clean test profile without matching global skills")
    opt.run.mkdir(mode=0o700)
    rows = []
    for case in schedule(tasks, opt.repeats, opt.descriptions):
        row = run_trial(opt, version, flags, *case)
        rows.append(row)
        tmp = opt.run / "pending.json"
        tmp.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        tmp.replace(opt.run / "rows.json")
        print(*case, row["status"], row["quality"], row["activation"], row["helper_ok"], flush=True)
        if (row["status"] != "ok" or row["changed"] or row["forbidden"]
                or (row["arm"] == "A" and (row["activation"] == "seen" or row["helper_ok"]))
                or (len(rows) >= 2 and not any(r["shell_ok"] or r["git_evidence"] for r in rows[-2:]))):
            raise SystemExit("Stopped on an environment or isolation check. Inspect rows.json.")


if __name__ == "__main__":
    main()
