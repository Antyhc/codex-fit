"""Count ERROR codes in one local UTF-8 JSONL file. Print no log messages."""
from collections import Counter
import heapq
import json
from pathlib import Path
import re
import stat
import sys


def local_file(name):
    path = Path(name)
    if path.anchor or ".." in path.parts or ":" in name or name == "-":
        raise ValueError
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError
    return path


def reject(_):
    raise ValueError


def summarize(stream):
    counts, first, invalid = Counter(), {}, 0
    for number, line in enumerate(stream, 1):
        try:
            row = json.loads(line.decode("utf-8-sig" if number == 1 else "utf-8"), parse_constant=reject)
            if not isinstance(row, dict) or not isinstance(row.get("level"), str):
                raise ValueError
            if row["level"] != "ERROR":
                continue
            code = row.get("code")
            if type(code) not in (str, int) or not re.fullmatch(r"[\w.-]{1,64}", str(code)):
                raise ValueError
        except (ValueError, RecursionError):
            invalid += 1
            continue
        key = str(code)
        counts[key] += 1
        if counts[key] <= 3:
            first.setdefault(key, []).append(number)
    top = heapq.nsmallest(5, counts, key=lambda key: (-counts[key], key))
    codes = {key: {"count": counts[key], "lines": first[key]} for key in top}
    return dict(errors=sum(counts.values()), codes=codes, invalid=invalid, omitted=len(counts) - len(top))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Expected one project-relative JSONL file.")
    try:
        with local_file(sys.argv[1]).open("rb") as source:
            print(json.dumps(summarize(source), separators=(",", ":")))
    except (OSError, ValueError):
        sys.exit("Cannot read this file. Choose a regular project file without links.")
