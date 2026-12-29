"""Measure six synthetic text payloads in UTF-8 bytes. No model or network."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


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
        proc = subprocess.run(["git", "--no-pager", "-c", "core.autocrlf=false", "-c", "core.filemode=false", *args],
                              cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
        if proc.returncode != expected:
            raise ValueError(f"Unexpected git {args[0]} exit code {proc.returncode}")
        return proc.stdout.replace(b"\r\n", b"\n")

    git("init", "--quiet", "--template=")

    def retry_files(cap):
        source = f"def clamp(retry_limit):\n    return min(max(retry_limit, 0), {cap})\n"
        cases = ["from src.retry import clamp", "", "def test_clamp():"]
        for n in range(-50, 50):
            cases.append(f"    assert clamp(retry_limit={n}) == {max(0, min(n, cap))}")
        cases[41] += " "  # One intentional whitespace issue in the staged test.
        return {"src/retry.py": source, "tests/test_retry.py": "\n".join(cases) + "\n"}

    files = retry_files(5)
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
                b"tests/test_retry.py:42: trailing whitespace.", ("+" + files["tests/test_retry.py"].splitlines()[41]).encode()]):
        raise ValueError("Unexpected staged files, status change or whitespace diagnostic")
    full = status + diff
    precommit = measure(len(full), "Staged src/retry.py and tests/test_retry.py. Untracked notes.txt. "
                        "Trailing space at tests/test_retry.py:42. Secrets not checked.", full if include_text else None)
    # The index now serves as the old version for a standalone PR example.
    for path, data in retry_files(10).items():
        (root / path).write_bytes(data.encode())
    patch = git("diff", "--abbrev=7", "--", *files)
    return {"search": search, "precommit": precommit,
            "diff": measure(len(patch), describe_patch(patch), patch if include_text else None)}


def describe_patch(patch):
    """Check the cap and every changed expectation in this particular synthetic diff."""
    text = patch.decode()
    caps = re.findall(r"^([+-])    return min\(max\(retry_limit, 0\), (\d+)\)$", text, re.M)
    if caps != [("-", "5"), ("+", "10")]:
        raise ValueError("Unexpected change to the retry cap")
    old, new = (int(value) for _, value in caps)
    changes = re.findall(r"^([+-])    assert clamp\(retry_limit=(\d+)\) == (\d+)$", text, re.M)
    inputs = range(old + 1, 50)
    expected = [(sign, str(n), str(min(n, cap))) for sign, cap in (("-", old), ("+", new)) for n in inputs]
    if changes != expected:
        raise ValueError("The changed assertions do not match the cap")
    return (f"src/retry.py:2 raises the retry cap from {old} to {new}. "
            f"{len(inputs)} assertions changed for inputs {inputs[0]}-{inputs[-1]}. "
            "Tests not run. Check the retry budget.")


def test_report_example(include_text=False):
    """Count cases and group the reasons in a generated JUnit report."""
    report = ET.Element("testsuite", tests="100", errors="6", failures="2", skipped="2")
    for group, count, tag, message in (
        ("rate", 6, "error", "setup failed, missing rates.csv"),
        ("retry", 2, "failure", "expected 3, got 5"),
        ("remote", 2, "skipped", "offline"),
        ("cart", 90, None, None),
    ):
        for index in range(1, count + 1):
            case = ET.SubElement(report, "testcase", name=f"test_{group}_{index}")
            if tag:
                ET.SubElement(case, tag, message=message)
    ET.indent(report)
    xml = ET.tostring(report, encoding="utf-8") + b"\n"
    suite = ET.fromstring(xml)
    counts = {key: int(suite.get(key)) for key in ("tests", "errors", "failures", "skipped")}
    groups = {}
    skipped = passed = 0
    for case in suite.findall("testcase"):
        if not len(case):
            passed += 1
        elif case[0].tag == "skipped":
            skipped += 1
        else:
            issue = (case[0].tag, case[0].get("message"))
            groups.setdefault(issue, []).append(case.get("name"))
    if (passed + skipped + sum(map(len, groups.values())) != counts["tests"] or skipped != counts["skipped"]
            or any(sum(len(names) for (tag, _), names in groups.items() if tag == kind) != counts[field]
                   for kind, field in (("error", "errors"), ("failure", "failures")))):
        raise ValueError("JUnit totals do not match the individual cases")
    details = [f"{len(names)} {tag}s ({names[0]}, {reason})." for (tag, reason), names in groups.items()]
    summary = f"{counts['tests']} tests. {passed} passed, {skipped} skipped. " + " ".join(details)
    return measure(len(xml), summary + " Check fixtures first.", xml if include_text else None)


def coverage_example(include_text=False):
    """Intersect the changed lines with a line coverage report for the same revision."""
    changed = {"src/cart.py": [19, 20, 21, 22, 23, 24], "src/rules.py": [8]}
    files = {}
    for module in ("cart", "orders", "shipping", "stock"):
        missed = [11, 22, 24, 51]
        hits = [n for n in range(1, 61) if n not in missed and n != 19]
        files[f"src/{module}.py"] = {"executed_lines": hits, "missing_lines": missed, "comments": [19]}
    raw = (json.dumps({"changed": changed, "files": files}, sort_keys=True) + "\n").encode()
    report = json.loads(raw)
    hits, gaps, unknown = set(), set(), set()
    for path, lines in report["changed"].items():
        data = report["files"].get(path, {})
        for line in lines:
            if line in data.get("executed_lines", []):
                hits.add((path, line))
            elif line in data.get("missing_lines", []):
                gaps.add((path, line))
            elif line not in data.get("comments", []):
                unknown.add((path, line))
    if (len(hits) != 3 or gaps != {("src/cart.py", 22), ("src/cart.py", 24)}
            or unknown != {("src/rules.py", 8)}):
        raise ValueError("Unexpected coverage for the changed lines")
    missed = ", ".join(f"{path}:{line}" for path, line in sorted(gaps))
    missing = ", ".join(f"{path}:{line}" for path, line in sorted(unknown))
    summary = (f"{len(hits)}/{len(hits) + len(gaps)} measured changed lines covered. "
               f"Missed {missed}. No data for {missing}.")
    return measure(len(raw), summary, raw if include_text else None)


def run(include_text=False):
    with tempfile.TemporaryDirectory(prefix="fit-example-") as directory:
        return {"logs": log_example(include_text), **git_examples(Path(directory).resolve(), include_text),
                "failed": test_report_example(include_text), "report": coverage_example(include_text)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--include-text", action="store_true", help="Include full synthetic inputs for token counting")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    # Keep the optional pipe to external tokenizers safe across Windows code pages.
    print(json.dumps(run(args.include_text), ensure_ascii=args.include_text, indent=2))
