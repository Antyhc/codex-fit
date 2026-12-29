"""List pending Git files and lines added with trailing spaces or tabs in the index."""
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys


def git(*args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
               GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", LC_ALL="C")
    name = "git.exe" if os.name == "nt" else "git"
    exe = next((p / name for p in map(Path, os.get_exec_path(env))
                if p.is_absolute() and p.resolve() != Path.cwd() and (p / name).is_file()), None)
    if exe is None:
        raise ValueError
    cmd = [exe, "--no-pager", "--literal-pathspecs", "-c", "core.fsmonitor=false", *args]
    return subprocess.run(cmd, check=True, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=60).stdout


def trailing_lines():
    # NUL-delimited raw headers keep unusual filenames separate from the patch text.
    diff = git("diff", "--cached", "--raw", "-z", "--no-ext-diff", "--no-textconv",
               "--no-color", "--no-renames", "--no-indent-heuristic", "-U0", "--patch")
    if not diff:
        return []
    raw, patch = diff.split(b"\0\0", 1)
    names = raw.decode("utf-8").split("\0")[1::2]
    issues, index, line = [], -1, None
    for part in patch.split(b"\n"):
        if part.startswith(b"diff --git "):
            index += 1
            line = None
        elif part.startswith(b"@@ "):
            header = re.match(rb"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", part)
            if not header or not 0 <= index < len(names):
                raise ValueError
            line = int(header[1])
        elif line is not None and part.startswith((b"+", b" ")):
            if part.startswith(b"+") and part.removesuffix(b"\r").endswith((b" ", b"\t")):
                issues.append(f"{names[index]}:{line}")
            line += 1
    if index + 1 != len(names):
        raise ValueError
    return issues


def summary():
    info = Path(".git").lstat()
    if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError
    # Status can invoke clean filters. Refuse repositories that configure them.
    keys = git("config", "--local", "--includes", "--name-only", "--list", "-z")
    if any(key.startswith(b"filter.") for key in keys.lower().split(b"\0")):
        raise ValueError
    files = dict(staged=[], unstaged=[], untracked=[], trailing=[])
    status = git("status", "--porcelain=v1", "--no-renames", "--ignore-submodules=dirty", "-uall", "-z")
    for record in status.decode("utf-8").split("\0"):
        if not record:
            continue
        xy, name = record[:2], record[3:]
        if xy in ("DD", "AU", "UD", "UA", "DU", "AA", "UU"):
            raise ValueError
        if xy == "??":
            files["untracked"].append(name)
            continue
        if xy[0] != " ":
            files["staged"].append(name)
        if xy[1] != " ":
            files["unstaged"].append(name)
    files["trailing"] = trailing_lines()
    omitted = sum(max(0, len(group) - 10) for group in files.values())
    return dict({key: sorted(group)[:10] for key, group in files.items()}, omitted=omitted)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit("Run from the Git project root without arguments.")
    try:
        print(json.dumps(summary(), separators=(",", ":")))
    except (OSError, ValueError, subprocess.SubprocessError):
        sys.exit("Check incomplete. Review Git, project root, filters and conflicts.")
