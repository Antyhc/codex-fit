"""One bounded wait outside Codex. Only --github-run invokes the networked gh client."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import time

MAX_BYTES = 4 * 1024 * 1024
FIELDS = "status,conclusion,jobs,headSha,attempt,databaseId"
ACTIVE = ("queued", "in_progress", "pending", "requested", "waiting")
FAILURES = ("failure", "timed_out", "startup_failure", "action_required")
CODES = {"passed": 0, "present": 0, "exited": 0, "failed": 1, "timeout": 3}


def positive(value):
    return type(value) is int and 0 < value <= 2**63 - 1


def identity(run):
    if not isinstance(run, dict):
        raise ValueError
    rid, sha, attempt = run.get("databaseId"), run.get("headSha"), run.get("attempt")
    if not (positive(rid) and positive(attempt) and isinstance(sha, str)
            and re.fullmatch("[0-9a-fA-F]{40}", sha)):
        raise ValueError
    return rid, sha.lower(), attempt


def classify(run, expect_jobs=None):
    """Report one attempt. A cancelled sibling must never mask another job's failure."""
    identity(run)
    jobs = run.get("jobs")
    if not isinstance(jobs, list):
        raise ValueError
    counts = dict(jobs=len(jobs), passed=0, failed=0, cancelled=0, pending=0, unknown=0)
    seen = set()
    for job in jobs:
        jid = job.get("databaseId") if isinstance(job, dict) else None
        if not positive(jid) or jid in seen:
            raise ValueError
        seen.add(jid)
        state, end = job.get("status"), job.get("conclusion")
        if state in ACTIVE and end in ("", None):
            kind = "pending"
        elif state != "completed":
            kind = "unknown"
        elif end == "success":
            kind = "passed"
        elif end in FAILURES:
            kind = "failed"
        elif end == "cancelled":
            kind = "cancelled"
        else:
            kind = "unknown"
        counts[kind] += 1
    state, end = run.get("status"), run.get("conclusion")
    if state in ACTIVE and end in ("", None):
        result = "waiting"
    elif counts["failed"] or end in FAILURES:
        result = "failed"
    elif (state == "completed" and end == "success" and jobs and counts["passed"] == len(jobs)
          and (expect_jobs is None or expect_jobs == len(jobs))):
        result = "passed"
    else:
        result = "incomplete"
    # GitHub can mark the run as failed when only a runner was cancelled.
    # Preserve the nonzero exit without implying a test actually failed.
    if (result == "failed" and state == "completed" and not counts["failed"]
            and counts["cancelled"] and counts["passed"] + counts["cancelled"] == len(jobs)
            and (expect_jobs is None or expect_jobs == len(jobs))):
        return dict(status=result, evidence="only_cancellations_visible", **counts)
    return dict(status=result, **counts)


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def decode(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def regular(name):
    """Relative paths in one trusted project. Never follow links to a different file."""
    path = Path(name)
    if path.anchor or ".." in path.parts or ":" in name or not path.parts:
        raise ValueError
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError
    return path


def running(pid):
    if os.name == "nt":
        # os.kill(pid, 0) can terminate the target on Windows. Only wait on a handle.
        import ctypes
        api = ctypes.WinDLL("kernel32", use_last_error=True)
        api.OpenProcess.restype = ctypes.c_void_p
        handle = api.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
        if not handle:
            if ctypes.get_last_error() == 87:  # no such PID
                return False
            raise OSError
        try:
            state = api.WaitForSingleObject(ctypes.c_void_p(handle), 0)
            if state not in (0, 258):
                raise OSError
            return state == 258
        finally:
            api.CloseHandle(ctypes.c_void_p(handle))
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def github_cli():
    # On Windows, executing "gh" by name can load a project-local executable.
    executable = shutil.which("gh.exe" if os.name == "nt" else "gh")
    if not executable or not Path(executable).is_absolute() or Path(executable).resolve().parent == Path.cwd():
        raise ValueError
    return executable


def fetch(repo, run_id, timeout):
    # Explicit repository, no shell, prompt, progress text or log download.
    proc = subprocess.run(
        [github_cli(), "run", "view", str(run_id), "--repo", "github.com/" + repo, "--json", FIELDS],
        env={**os.environ, "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1", "GH_NO_EXTENSION_UPDATE_NOTIFIER": "1"},
        stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=min(timeout, 30))
    return decode(proc.stdout)


def wait(args):
    if args.run_json is not None:
        with regular(args.run_json).open("rb") as stream:
            return classify(decode(stream.read(MAX_BYTES + 1)), args.expect_jobs)
    deadline = time.monotonic() + args.timeout
    pinned = None
    observed = False
    while True:
        if args.file is not None:
            try:
                regular(args.file)
                return {"status": "present"}
            except FileNotFoundError:
                pass
        elif args.pid is not None:
            if not running(args.pid):
                return {"status": "exited" if observed else "not_found"}
            observed = True
        else:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return {"status": "timeout"}
            run = fetch(args.repo, args.github_run, remaining)
            current = identity(run)
            if current[0] != args.github_run or (pinned and current != pinned):
                return {"status": "changed"}
            pinned = current
            summary = classify(run, args.expect_jobs)
            if summary["status"] != "waiting":
                return summary
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return {"status": "timeout"}
        time.sleep(min(15 if args.github_run else 1, remaining))


class CLI(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError  # argparse errors can include a private path or argument


def main():
    parser = CLI(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--file", help="Project-relative completion marker")
    mode.add_argument("--pid", type=int, help="Local process ID")
    mode.add_argument("--run-json", help="Read one saved gh run view snapshot and return immediately")
    mode.add_argument("--github-run", type=int, help="Allow gh to check this run on github.com")
    parser.add_argument("--repo", help="OWNER/REPO, only with --github-run")
    parser.add_argument("--expect-jobs", type=int, help="Expected job count for this run")
    parser.add_argument("--timeout", type=int, default=600, help="Seconds, 1..86400 (default 600)")
    try:
        args = parser.parse_args()
        online = args.github_run is not None
        if not 1 <= args.timeout <= 86400 or (args.pid is not None and not 0 < args.pid < 2**31):
            raise ValueError
        if online != (args.repo is not None) or (online and (
                not positive(args.github_run) or not re.fullmatch(r"[a-zA-Z0-9][\w-]*/[\w][\w.-]*", args.repo, re.ASCII))):
            raise ValueError
        if args.expect_jobs is not None and (not positive(args.expect_jobs) or
                                             (not online and args.run_json is None)):
            raise ValueError
        report = wait(args)
    except subprocess.TimeoutExpired:
        report = {"status": "timeout"}
    except (ValueError, RecursionError, OSError, subprocess.SubprocessError):
        report = {"status": "unavailable"}
    except KeyboardInterrupt:
        report = {"status": "interrupted"}
    print(json.dumps(report, separators=(",", ":")))
    return CODES.get(report["status"], 2)


if __name__ == "__main__":
    raise SystemExit(main())
