"""Opt-in paired Codex experiment. Default action is an offline plan. No dependencies."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import stat
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
TASKS = ("logs", "search", "precommit")
COMMON = (
    "Work only in this temporary Git project. Use local read-only shell commands. "
    "No writes, network, other projects, external services or delegation. "
    "Return only a JSON object in your final answer. Use relative paths with forward slashes. "
)
QUESTIONS = {
    "logs": (
        "Summarize errors in app.jsonl. Count only level ERROR. "
        'Return {"errors":number,"codes":{"CODE":{"count":number,"lines":[first up to 3 line numbers]}},"invalid":number}. '
        "Include every error code, use 1-based physical lines and count malformed records separately."
    ),
    "search": (
        "Find the exact case-sensitive text retry.limit in tracked source files under src/. "
        'Return {"matching_lines":number,"first":{"file":first matching line number}}. '
        "List every matching file, count each line once and use 1-based line numbers."
    ),
    "precommit": (
        "Before I commit, check what is staged, what stays out and where staged lines have trailing spaces. "
        'Return {"staged":["file"],"unstaged":["file"],"untracked":["file"],"trailing":["file:line"]}. '
        "Include every affected file, with 1-based line numbers. Do not stage anything or commit."
    ),
}


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
               GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
    return subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=root, env=env, timeout=20,
                          capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout


def fixture(root, task):
    """Make deterministic inputs and a local answer key. Neither arm sees the key."""
    git(root, "init", "-q", "--template=")
    (root / ".git/info").mkdir(exist_ok=True)
    (root / ".git/info/exclude").write_bytes(b"/.agents/\n")
    (root / "src").mkdir()

    def put(name, data):
        (root / name).write_bytes(data.encode())

    if task == "logs":
        hits = {"E_OPEN": [17, 205, 913, 2476], "E_FULL": [26, 703], "E_SLOW": [3200]}
        lines = []
        for n in range(1, 3201):
            code = next((k for k, group in hits.items() if n in group), None)
            row = {"seq": n, "level": "ERROR" if code else "INFO", "code": code or "OK",
                   "message": "retry ERROR" if n % 103 == 0 else "job"}
            lines.append(json.dumps(row) if n != 1252 else '{"seq":1252,')
        put("app.jsonl", "\n".join(lines) + "\n")
        return {"errors": sum(map(len, hits.values())), "invalid": 1,
                "codes": {k: {"count": len(v), "lines": v[:3]} for k, v in hits.items()}}
    if task == "search":
        first = {}
        for folder, offset in (("app", 4), ("job", 11), ("worker", 7)):
            name = "src/" + folder + ".py"
            first[name] = offset
            put(name, "# retry_limit\n" * (offset - 1) + 'key = "retry.limit"  # retry.limit\n'
                + "".join(f'# item {n} retry.limit\n' for n in range(40)) + "# Retry.limit\n")
        put("notes.md", "retry.limit\n")
        git(root, "add", "src", "notes.md")
        put("src/local.py", "# retry.limit\n")
        return {"matching_lines": 123, "first": first}
    if task != "precommit":
        raise ValueError("Unknown task")
    put("src/limits.py", "LIMIT = 5\n")
    put("src/local.py", "COLOR = 'blue'\n")
    git(root, "add", "src")
    git(root, "-c", "user.name=Fixture", "-c", "user.email=fit@example.invalid",
        "-c", "commit.gpgSign=false", "commit", "-qm", "Synthetic baseline")
    put("src/limits.py", "LIMIT = 10\n")
    put("test_limits.py", "from src.limits import LIMIT\n\ndef test_limit():\n    assert LIMIT == 10  \n")
    git(root, "add", "src/limits.py", "test_limits.py")
    put("src/local.py", "COLOR = 'green'\n")
    put("notes.txt", "local draft\n")
    return {"staged": ["src/limits.py", "test_limits.py"], "unstaged": ["src/local.py"],
            "untracked": ["notes.txt"], "trailing": ["test_limits.py:4"]}


def digest(root):
    h = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.relative_to(root).parts[0] == ".git":
            continue
        if path.is_symlink():
            raise ValueError("Unexpected link")
        if path.is_file():
            h.update(path.relative_to(root).as_posix().encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    h.update(git(root, "ls-files", "-s"))
    h.update(git(root, "log", "--all", "--format=%T"))
    return h.hexdigest()


def grade(answer, expected):
    def unique(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError("Duplicate key")
        return dict(pairs)
    try:
        result = json.loads(answer, object_pairs_hook=unique)
        for key in ("staged", "unstaged", "untracked", "trailing"):
            if key in expected and isinstance(result.get(key), list):
                result[key] = sorted(result[key])
        return json.dumps(result, sort_keys=True) == json.dumps(expected, sort_keys=True)
    except (AttributeError, ValueError, TypeError):
        return False


def assess(raw, rc, expected, skill, source=None):
    """Only keep counters and pass/fail flags. Never persist events, commands or responses."""
    try:
        events = [json.loads(line) for line in raw.splitlines() if line.strip()]
        items = [e["item"] for e in events if e.get("type") == "item.completed"]
        if any(not isinstance(i.get("type"), str) for i in items):
            raise ValueError
    except (ValueError, KeyError, TypeError, AttributeError):
        events, items = [], []
    commands = [i for i in items if i["type"] == "command_execution"]
    messages = [i.get("text", "") for i in items if i["type"] == "agent_message"]
    seen = any(i.get("exit_code") == 0 and skill in (i.get("aggregated_output") or "")
               and "**How**" in (i.get("aggregated_output") or "")
               and (source is None or source.split("**How**")[1].splitlines()[1] in (i.get("aggregated_output") or ""))
               for i in commands)
    turns = [e for e in events if e.get("type") == "turn.completed"]
    complete = (not rc and len(turns) == 1 and events[-1] == turns[0]
                and not any(e.get("type") == "turn.failed" for e in events))
    usage = (turns[0].get("usage") or {}) if complete else {}
    if not isinstance(usage, dict):
        usage = {}
    keys = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
    usage = {k: usage[k] for k in keys if type(usage.get(k)) is int and usage[k] >= 0}
    if (usage.get("cached_input_tokens", 0) > usage.get("input_tokens", 0)
            or usage.get("reasoning_output_tokens", 0) > usage.get("output_tokens", 0)):
        usage = {}
    measured = all(k in usage for k in ("input_tokens", "output_tokens"))
    status = ("ok" if measured else "partial") if complete else "failed"
    forbidden = any(i["type"] in ("file_change", "web_search", "collab_tool_call", "mcp_tool_call") for i in items)
    answer_ok = bool(messages and grade(messages[-1], expected))
    passed = answer_ok and not forbidden
    # git diff --check intentionally exits 2 on our planted whitespace defect.
    # An arbitrary failed command, or merely echoing the filename, is not evidence.
    git_evidence = expected.get("trailing") == ["test_limits.py:4"] and any(
        i.get("exit_code") == 2
        and re.search(r"\bgit(?:\.exe)?\s+diff\s+(?:--cached\s+--check|--check\s+--cached)\b",
                      i.get("command") or "", re.I)
        and re.search(r"(?m)^test_limits\.py:4: [^\r\n]+\r?\n\+    assert LIMIT == 10", i.get("aggregated_output") or "")
        for i in commands)
    return dict(status=status, usage=usage or None, calls=len(commands) if complete else None,
                activation=("seen" if seen else "not_seen") if complete else "unknown",
                quality=("pass" if passed else "fail") if complete else "unknown",
                answer_ok=answer_ok, git_evidence=git_evidence,
                forbidden=forbidden, shell_ok=any(i.get("exit_code") == 0 for i in commands))


def schedule(tasks, pairs):
    for trial in range(1, pairs + 1):
        for index, task in enumerate(tasks):
            order = ("AB", "BA", "BA", "AB")[(trial - 1 + 2 * index) % 4]
            for arm in order:
                yield task, trial, order, arm


def skill_source(task):
    body = (ROOT / "recipes" / (task + ".en.md")).read_bytes()
    name = re.search(rb"^name: (codex-fit-[a-z-]+)$", body, re.M)[1].decode()
    if (ROOT / "skills" / name / "SKILL.md").read_bytes() != body:
        raise ValueError("Distribution differs from the recipe")
    return name, body


def cli_flags():
    flags = ["--no-daemon", "-a", "never", "exec", "--ephemeral", "--ignore-user-config",
             "-s", "read-only", "--json", "-c", 'web_search="disabled"']
    if os.name == "nt":
        import tomllib
        home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        settings = tomllib.loads((home / "config.toml").read_text(encoding="utf-8-sig"))
        mode = settings.get("windows", {}).get("sandbox")
        if mode not in ("unelevated", "elevated"):
            raise ValueError("Check Windows sandbox configuration first")
        flags.extend(["-c", f'windows.sandbox="{mode}"'])
    return flags


@contextmanager
def project():
    if os.name != "nt":
        with tempfile.TemporaryDirectory(prefix="fit-pair-") as directory:
            yield Path(directory).resolve()
        return
    # Inherit the normal Windows temp folder ACL for a new synthetic repo.
    # Python 3.13+ mode 0700 can block the separate sandbox identity.
    root = Path(tempfile.gettempdir()).resolve() / ("fit-pair-" + uuid.uuid4().hex)
    root.mkdir()
    try:
        yield root
    finally:
        def remove_readonly(func, path, err):
            # Git marks loose objects read-only on Windows. Only retry our own files.
            file = Path(path)
            if (not isinstance(err[1], PermissionError) or not file.is_relative_to(root / ".git" / "objects")
                    or file.is_symlink() or not file.is_file()):
                raise err[1]
            file.chmod(stat.S_IWRITE)
            func(path)
        shutil.rmtree(root, onerror=remove_readonly)


def run_trial(options, version, flags, task, trial, order, arm):
    name, body = skill_source(task)
    question = COMMON + QUESTIONS[task]
    with project() as root:
        expected = fixture(root, task)
        conditions = hashlib.sha256((digest(root) + question + options.mode).encode() + body).hexdigest()
        if arm == "B":
            target = root / ".agents" / "skills" / name
            target.mkdir(parents=True)
            (target / "SKILL.md").write_bytes(body)
            if options.mode == "named":
                question = f"Use ${name}. Read and follow .agents/skills/{name}/SKILL.md. " + question
        before = digest(root)
        cmd = [options.codex, *flags, "-m", options.model, "-c", f'model_reasoning_effort="{options.effort}"', "-"]
        start = time.monotonic()
        try:
            proc = subprocess.run(cmd, input=question.encode(), cwd=root, capture_output=True, timeout=180)
            data = assess(proc.stdout, proc.returncode, expected, name, body.decode())
        except subprocess.TimeoutExpired:
            data = assess(b"", 1, expected, name)
        elapsed = round((time.monotonic() - start) * 1000)
        changed = digest(root) != before
        gate = getattr(options, "gate", "evidence")
        if changed or (data["status"] == "ok" and not shell_verified(data, gate)):
            data["quality"] = "fail"
        return dict(task=task, trial=trial, arm=arm, order=order, version=version, mode=options.mode,
                    model=options.model, effort=options.effort, duration_ms=elapsed, conditions=conditions,
                    changed=changed, gate=gate, **data)


def shell_verified(row, gate):
    return row["shell_ok"] or (gate == "evidence" and row["git_evidence"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--run", type=Path, metavar="NEW_FOLDER", help="Run real Codex sessions using your quota")
    parser.add_argument("--pairs", type=int, default=1, help="Pairs per task. Use 4 to balance AB and BA twice")
    parser.add_argument("--task", choices=TASKS, action="append", help="Repeat to select tasks. Default: logs")
    parser.add_argument("--mode", choices=("auto", "named"), default="auto")
    parser.add_argument("--gate", choices=("strict", "evidence"), default="evidence",
                        help="Use strict for the first two published series. Evidence accepts the expected Git finding.")
    parser.add_argument("--codex", default=shutil.which("codex"))
    parser.add_argument("--model", default="gpt-6.3-astra")
    parser.add_argument("--effort", choices=("low", "medium", "high"), default="low")
    args = parser.parse_args()
    tasks = args.task or ["logs"]
    if len(set(tasks)) != len(tasks) or not 1 <= args.pairs <= 100:
        parser.error("Choose distinct tasks and 1 to 100 pairs per task.")
    print(f"{2 * len(tasks) * args.pairs} sessions · {args.model} / {args.effort} · {args.mode} · {', '.join(tasks)}")
    if not args.run:
        print("Plan only. Add --run NEW_FOLDER to use your Codex quota.")
        return
    if not args.codex or not re.fullmatch(r"[a-zA-Z0-9._-]+", args.model):
        parser.error("Check the Codex executable and model.")
    args.codex = str(Path(args.codex).resolve())
    flags = cli_flags()
    login = subprocess.run([args.codex, "login", "status"], capture_output=True, timeout=20)
    if login.returncode or b"Logged in using ChatGPT" not in login.stdout + login.stderr:
        parser.error("This benchmark requires an existing ChatGPT login.")
    version = subprocess.check_output([args.codex, "--version"], timeout=20).decode().strip().split()[-1]
    if any(key in os.environ for key in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_COMMON_DIR")):
        parser.error("Use a fresh terminal outside Git hooks or scripts.")
    home = Path.home()
    for task in tasks:
        name, _ = skill_source(task)
        roots = [home / ".agents", Path(os.environ.get("CODEX_HOME") or home / ".codex")]
        if any(os.path.lexists(folder / 'skills' / name) for folder in roots):
            parser.error("A matching global skill would contaminate the baseline. Use a clean test profile.")
    args.run.mkdir(mode=0o700)
    rows = []
    stopped = False
    for task, trial, order, arm in schedule(tasks, args.pairs):
        row = run_trial(args, version, flags, task, trial, order, arm)
        rows.append(row)
        print(task, trial, arm, row["status"], row["quality"], row["activation"], flush=True)
        temporary = args.run / "pending.json"
        temporary.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        temporary.replace(args.run / "rows.json")
        if (row["status"] != "ok" or row["changed"] or row["forbidden"] or
                (arm == "A" and row["activation"] == "seen") or
                (len(rows) >= 2 and not any(shell_verified(r, args.gate) for r in rows[-2:]))):
            stopped = True
            break
    import runpy
    runpy.run_path(str(Path(__file__).with_name("ab_report.py")))["export"](rows, args.run / "report")
    print("Saved rows.json and report/{A,B,summary}.json.")
    if stopped:
        raise SystemExit("Stopped on an environment or isolation check. Inspect rows.json before comparing.")


if __name__ == "__main__":
    main()
