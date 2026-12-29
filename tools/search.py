"""Count literal matching lines in tracked UTF-8 working files below one directory."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


def check_path(path, directory):
    if path.anchor or ".." in path.parts or (os.name == "nt" and ":" in str(path)):
        raise ValueError
    for part in (*reversed(path.parents), path):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError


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


def search(needle, folder, *, details=False):
    if not needle or "\n" in needle or "\r" in needle:
        raise ValueError
    check_path(Path(".git"), True)
    check_path(folder, True)
    files = git("ls-files", "-z", "--cached", "--", folder.as_posix())
    total, matched, first = 0, 0, {}
    skipped = dict(binary=0, missing=0, non_utf8=0)
    earliest = []
    for name in sorted(set(files.decode("utf-8").split("\0")) - {""}):
        path = Path(name)
        if not path.is_relative_to(folder):
            raise ValueError
        hits = 0
        try:
            check_path(path, False)
            with path.open("rb") as source:
                for number, line in enumerate(source, 1):
                    if b"\0" in line:
                        skipped["binary"] += 1
                        hits = 0
                        break
                    if needle in line.decode("utf-8"):
                        if not hits:
                            start = number
                        hits += 1
        except FileNotFoundError:
            skipped["missing"] += 1
            continue
        except UnicodeDecodeError:
            skipped["non_utf8"] += 1
            continue
        if hits:
            total += hits
            matched += 1
            if details:
                earliest.append((start, name))
                earliest.sort()
                del earliest[5:]
            elif matched <= 5:
                first[name] = start
    if details:
        first = {name: n for n, name in earliest}
        return dict(matching_lines=total, first=first, omitted=matched - len(first), skipped=skipped)
    return dict(matching_lines=total, first=first, omitted=matched - len(first))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Expected literal text and a project-relative directory.")
    try:
        print(json.dumps(search(sys.argv[1], Path(sys.argv[2])), separators=(",", ":")))
    except (OSError, ValueError, subprocess.SubprocessError):
        sys.exit("Search incomplete. Check Git, repository root, search text, paths and links.")
