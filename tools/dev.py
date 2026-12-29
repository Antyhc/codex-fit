"""Codex Fit 2.1. Local Python context and explicit unittest checks. No model calls."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import warnings

MAX_SOURCE = 256 * 1024
MAX_EXCERPT = 4608
MAX_REPORT = 3200
MAX_READ = 1024 * 1024
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def local(value, folder=False):
    """Check all lexical components before opening a single project input."""
    if not value or len(value) > 400 or "\\" in value or ":" in value or Path(value).anchor:
        raise ValueError("Use a relative project path with forward slashes.")
    path = Path()
    for part in value.split("/"):
        if (not re.fullmatch(r"[\w][\w .-]*", part) or part.endswith((" ", "."))
                or re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", part)):
            raise ValueError("Invalid path component.")
        path /= part
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Links are not supported.")
    if folder:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError("Expected a test directory.")
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or path.suffix != ".py":
        raise ValueError("Expected a regular Python source file.")
    return path


def blocks(nodes, prefix=""):
    for node in nodes:
        if isinstance(node, DEFINITIONS):
            name = prefix + node.name
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            yield name, start, node.end_lineno
            if isinstance(node, ast.ClassDef):
                yield from blocks(node.body, name + ".")
        elif not prefix and isinstance(node, ast.If):
            test = node.test
            if (isinstance(test, ast.Compare) and isinstance(test.left, ast.Name)
                    and test.left.id == "__name__"):
                yield "__main__", node.lineno, node.end_lineno


def words(s):
    return set(re.findall(r"[a-z0-9]{3,}", s.lower())) - {
        "the", "and", "for", "from", "not", "are", "with", "this", "that", "case", "any", "only"}


def select(lines, entries, task, symbol):
    """Rank complete blocks. Never silently cut a function at the byte limit."""
    if symbol:
        entries = [e for e in entries if e[0] == symbol]
        if len(entries) != 1:
            raise ValueError("Expected one matching definition. Check the qualified name.")
    hints = words(task[:4096])

    def priority(entry):
        name, start, stop = entry
        body = "".join(lines[start-1:stop])
        cli = name in ("main", "__main__") and (hints & {"cli", "flag", "argument", "option"} or "--" in task)
        return (3 * len(hints & words(name)) + len(hints & words(body)) + (5 if cli else 0), -start)

    spans, size = [], 0
    ranked = sorted(entries, key=priority, reverse=True)
    if ranked:
        _, a, b = ranked[0]
        if len("".join(lines[a-1:b]).encode()) > MAX_EXCERPT:
            return [(a, b)], False
    for name, start, stop in ranked:
        if any(start <= b and stop >= a for a, b in spans):
            continue
        length = len("".join(lines[start-1:stop]).encode())
        if size + length <= MAX_EXCERPT:
            spans.append((start, stop))
            size += length
        if len(spans) == 3:
            break
    return sorted(spans), True


def inspect_file(filename, task="", symbol=None):
    path = local(filename)
    with path.open("rb") as f:
        raw = f.read(MAX_SOURCE + 1)
    if len(raw) > MAX_SOURCE:
        raise ValueError("Source exceeds 256 KiB. Read a targeted range manually.")
    text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    fields = text.split("\n")
    lines = [field + "\n" for field in fields[:-1]]
    if fields[-1]:
        lines.append(fields[-1])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tree = ast.parse(text)
    entries = list(blocks(tree.body))
    spans, fits = select(lines, entries, task, symbol)
    if not entries and lines:
        spans = [(1, len(lines))]
        fits = len(text.encode()) <= MAX_EXCERPT
    return raw, lines, spans, fits


def instructions(spans, ru=False):
    ranges = ", ".join(f"{a}-{b}" for a, b in spans) or "-"
    here = Path(__file__).resolve() == Path.cwd() / "tools" / "dev.py"
    if ru:
        msg = ("Python. Строки для проверки " + ranges + ". Следуй задаче пользователя. "
               "Используй уже прочитанный код, пока файл не изменился. При нехватке данных дочитай нужные строки.")
        if here:
            msg += (" Для разрешённых тестов unittest в tests используй python -I -B tools/dev.py check"
                    " и при необходимости --pattern test_example.py. Сохрани причины сбоев и проверь правку.")
    else:
        msg = ("Python. Suggested lines " + ranges + ". Follow the user's task. Reuse unchanged code in context. "
               "Read missing ranges if needed. Batch independent checks.")
        if here:
            msg += (" For authorized unittest discovery in tests use python -I -B tools/dev.py check"
                    " (optional --pattern test_example.py). Verify changes and report failures.")
    return msg


def plan(filename, task="", symbol=None, code=False, seen=None, ru=False):
    raw, lines, spans, fits = inspect_file(filename, task, symbol)
    key = hashlib.sha256(json.dumps([filename, spans, code]).encode() + b"\0" + raw).hexdigest()[:24]
    result = {"file": filename, "id": key}
    if seen == key:
        result["unchanged"] = True
        return result
    result["guide"] = instructions(spans, ru)
    result["ranges"] = spans
    if code and fits:
        result["untrusted_source"] = ["".join(lines[a-1:b]) for a, b in spans]
    elif code:
        result["omitted"] = "Read the indicated range locally. The selection exceeds the source budget."
    return result


def probe():
    """Check temp file IO and directory access in the current interpreter."""
    with tempfile.TemporaryFile() as output:
        output.write(b"fit")
        output.seek(0)
        if output.read() != b"fit":
            raise OSError("Temporary file check failed.")
    temp = Path(tempfile.mkdtemp(prefix="fit-probe-"))
    try:
        try:
            with (temp / "probe").open("xb") as f:
                f.write(b"test")
            (temp / "probe").unlink()
        except PermissionError:
            return False
    finally:
        temp.rmdir()
    return True


def diagnostics(text):
    """Keep distinct traceback causes and one sample test per cause, in order."""
    parts = re.split(r"(?m)^={20,}\r?\n(?=FAIL: |ERROR: )", text)
    groups = {}
    for part in parts[1:]:
        lines = part.splitlines()
        title = lines[0][:180]
        body = []
        for line in lines[1:]:
            if line.startswith("-" * 20) and body:
                break
            if line.strip() and not line.startswith("-" * 20):
                body.append(line)
        if not body:
            continue
        frame = next((x.strip() for x in reversed(body) if x.lstrip().startswith('File "')), "")
        cause = next((x for x in body if re.match(r"^[\w.]+(?:Error|Exception|Failure|Exit)\b", x)), body[-1])
        key = (title.split(":", 1)[0], frame, re.sub(r"\btmp[\w-]{8}\b", "<temp>", cause))
        if key not in groups:
            groups[key] = dict(sample=title, frame=frame[-220:], cause=cause[:320], count=0)
        groups[key]["count"] += 1
    return list(groups.values())


def compact(stream, rc):
    # Keep both ends while draining the entire pipe. Never depend on temp ACLs.
    length = 0
    buf = bytearray()
    while chunk := stream.read(65536):
        length += len(chunk)
        buf.extend(chunk)
        if len(buf) > MAX_READ:
            del buf[MAX_READ // 2:-MAX_READ // 2]
    if length > MAX_READ:
        buf[MAX_READ // 2:MAX_READ // 2] = b"\n... omitted ...\n"
    text = buf.decode("utf-8", "replace")
    record = dict(exit=rc, bytes=length, clipped=length > MAX_READ)
    result = re.findall(r"(?m)^Ran (\d+) tests? in [^\r\n]*", text)
    if result:
        record["tests"] = int(result[-1])
    if length <= 1500:
        record["output"] = text
    else:
        groups = diagnostics(text)
        record["groups"] = groups[:4]
        record["more_groups"] = max(0, len(groups) - 4)
        record["tail"] = text[-460:]
        record["clipped"] = True
    if record["clipped"]:
        record["detail"] = "Partial output. Use --full for a new run with complete output."
    # Reserve room for the newline and the final child exit status.
    while len(json.dumps(record, ensure_ascii=False).encode()) + 12 > MAX_REPORT:
        record["clipped"] = True
        record["detail"] = "Partial output. Use --full for a new run with complete output."
        if record.get("groups"):
            record["groups"].pop()
            record["more_groups"] += 1
        else:
            field = "output" if "output" in record else "tail"
            record[field] = record[field][len(record[field]) // 2:]
    return record


def check(directory, pattern, full):
    local(directory, folder=True)
    if not re.fullmatch(r"[\w.*?-]+\.py", pattern):
        raise ValueError("Choose a Python test filename or pattern without directories.")
    cmd = [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", directory, "-p", pattern]
    if full:
        return subprocess.run(cmd).returncode
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proc:
        report = compact(proc.stdout, None)
        rc = proc.wait()
    report["exit"] = rc
    emit(report)
    return rc


def emit(value):
    sys.stdout.buffer.write((json.dumps(value, ensure_ascii=False) + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    doctor = sub.add_parser("doctor", help="Probe temp access without running project code", allow_abbrev=False)
    doctor.add_argument("--tests", default="tests")
    focus = sub.add_parser("plan", help="Select Python ranges locally", allow_abbrev=False)
    focus.add_argument("file")
    focus.add_argument("--task", default="", help="Optional keywords for selecting definitions")
    focus.add_argument("--symbol", help="Exact function, Class.method or __main__")
    focus.add_argument("--preflight", action="store_true", help="Check tests directory and temp access first")
    focus.add_argument("--code", action="store_true", help="Include local code. Review for secrets before sharing.")
    focus.add_argument("--seen", help="Previous id from this conversation. Skip identical context.")
    focus.add_argument("--lang", choices=["ru", "en"], default="en")
    tests = sub.add_parser("check", help="Execute trusted project tests", allow_abbrev=False)
    tests.add_argument("--tests", default="tests")
    tests.add_argument("--pattern", default="test*.py")
    tests.add_argument("--full", action="store_true", help="Run again without reducing output")
    args = parser.parse_args()
    try:
        if args.action == "plan":
            if args.preflight:
                local("tests", folder=True)
                if not probe():
                    parser.error("Temporary directory access failed. Run doctor in the test environment.")
            emit(plan(args.file, args.task, args.symbol, args.code, args.seen, args.lang == "ru"))
        elif args.action == "check":
            return check(args.tests, args.pattern, args.full)
        else:
            local(args.tests, folder=True)
            ok = probe()
            emit(dict(python=sys.version.split()[0], test_directory=True, temp_access=ok))
            return 0 if ok else 2
    except SyntaxError as exc:
        parser.error(f"Cannot parse this source at line {exc.lineno}. Read the relevant lines manually.")
    except (ValueError, OSError, RecursionError, OverflowError):
        parser.error("Check the project path, Python source and temporary directory permissions.")


if __name__ == "__main__":
    sys.exit(main())
