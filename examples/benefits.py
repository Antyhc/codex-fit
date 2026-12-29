"""Measure three synthetic text payloads in UTF-8 bytes. No model or network."""
import argparse
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile


def measure(full_bytes, summary, text=None):
    brief_bytes = len((summary + "\n").encode())
    result = {"full_bytes": full_bytes, "summary_bytes": brief_bytes,
              "reduction_pct": round(100 * (1 - brief_bytes / full_bytes), 3),
              "summary": summary}
    if text is not None:
        result["text"] = text.decode("utf-8")
    return result


def log_example(include_text=False):
    dataset = runpy.run_path(str(Path(__file__).with_name("log_demo.py")))["dataset"]
    full_bytes, errors = 0, {}
    raw = bytearray() if include_text else None
    for number, line in enumerate(dataset(), 1):
        encoded = (line + "\n").encode()
        full_bytes += len(encoded)
        if raw is not None:
            raw.extend(encoded)
        code = json.loads(line)["code"]
        if code != "OK":
            errors.setdefault(code, []).append(number)
    if errors != {"E_IO": [1, 5000], "E_Карта": [10000]}:
        raise ValueError("Unexpected error locations")
    counts = [f"{code} x{len(rows)} at {', '.join(map(str, rows[:3]))}" for code, rows in errors.items()]
    return measure(full_bytes, f"{sum(map(len, errors.values()))} errors. " +
                   ". ".join(counts) + ". 0 omitted, 0 unparsed.", raw)


def git_examples(root, include_text=False):
    # Do not inherit GIT_DIR, hooks, user configuration or locale from the caller.
    env = {k: os.environ[k] for k in ("PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC") if k in os.environ}
    env.update(HOME=str(root), USERPROFILE=str(root), XDG_CONFIG_HOME=str(root), LC_ALL="C",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_DEFAULT_HASH="sha1")

    def git(*args, expected=0):
        proc = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.filemode=false", *args],
                              cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
        if proc.returncode != expected:
            raise ValueError(f"Unexpected git {args[0]} exit code {proc.returncode}")
        return proc.stdout.replace(b"\r\n", b"\n")

    git("init", "--quiet", "--template=")
    source = "def clamp(retry_limit):\n    return min(max(retry_limit, 0), 5)\n"
    cases = ["from src.retry import clamp", "", "def test_clamp():"]
    for n in range(-50, 50):
        cases.append(f"    assert clamp(retry_limit={n}) == {max(0, min(n, 5))}")
    cases[41] += " "  # One intentional whitespace issue in the staged test.
    files = {"src/retry.py": source, "tests/test_retry.py": "\n".join(cases) + "\n"}
    for path, data in files.items():
        (root / path).parent.mkdir()
        (root / path).write_bytes(data.encode())
    git("add", "--", *files)
    (root / "notes.txt").write_bytes(b"Not staged\n")

    matches = git("grep", "-n", "-F", "-e", "retry_limit", "--", "src/", "tests/")
    lines = matches.decode().splitlines()
    expected = [f"{path}:{i}:{line}" for path, data in files.items()
                for i, line in enumerate(data.splitlines(), 1) if "retry_limit" in line]
    if lines != expected:
        raise ValueError("Search missed a line or changed its location")
    search = measure(len(matches), f"{len(lines)} matches. src/retry.py:1-2 defines and clamps retry_limit. "
                                   f"tests/test_retry.py:4-103 checks {len(lines)-2} inputs.",
                     matches if include_text else None)

    status = git("status", "--short")
    diff = git("diff", "--cached", "--abbrev=7")
    check = git("diff", "--cached", "--check", expected=2)
    if (status.splitlines() != [b"A  src/retry.py", b"A  tests/test_retry.py", b"?? notes.txt"]
            or status != git("status", "--short") or check.splitlines() != [
                b"tests/test_retry.py:42: trailing whitespace.", ("+" + cases[41]).encode()]):
        raise ValueError("Unexpected staged files, status change or whitespace diagnostic")
    full = status + diff
    precommit = measure(len(full), "Staged src/retry.py and tests/test_retry.py. Untracked notes.txt. "
                        "Trailing space at tests/test_retry.py:42. Secrets not checked.", full if include_text else None)
    return {"search": search, "precommit": precommit}


def run(include_text=False):
    with tempfile.TemporaryDirectory(prefix="fit-example-") as directory:
        return {"logs": log_example(include_text), **git_examples(Path(directory).resolve(), include_text)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--include-text", action="store_true", help="Include full synthetic inputs for token counting")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    # Keep the optional pipe to external tokenizers safe across Windows code pages.
    print(json.dumps(run(args.include_text), ensure_ascii=args.include_text, indent=2))
