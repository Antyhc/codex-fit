"""Codex Fit: read-only local hints. Python 3.10+, standard library only."""
import argparse
import ctypes
import json
import sys
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
from collections import Counter
from itertools import islice

GIB = 1024**3
SKIP = {"node_modules", "vendor", "target", "obj", "bin", "out", "build",
        "dist", "packages", "venv", "__pycache__", "coverage"}
EXT = {".cs": "dotnet", ".csproj": "dotnet", ".sln": "dotnet", ".dll": "dll",
       ".py": "python", ".pyi": "python", ".ts": "web", ".tsx": "web",
       ".js": "web", ".jsx": "web", ".html": "web", ".css": "web",
       ".rs": "rust", ".jsonl": "logs", ".ndjson": "logs", ".log": "logs",
       ".xml": "xml", ".json": "json", ".csv": "csv"}
MANIFEST = {"pyproject.toml": "python", "package.json": "web",
            "cargo.toml": "rust", "requirements.txt": "python"}
COMMANDS = ("codex", "git", "rg", "fastsh", "ast-grep", "ilspycmd",
            "python3", "python", "dotnet", "node", "cargo", "pre-commit", "betterleaks")


def read_number(filename):
    try:
        return int(Path(filename).read_text(encoding="ascii").strip())
    except (OSError, ValueError):
        return None


def memory():
    """Only numeric OS counters. Missing readings stay unknown."""
    total = available = None
    try:
        if os.name == "nt":
            class Status(ctypes.Structure):
                _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32)] + [
                    (name, ctypes.c_uint64) for name in
                    ("physical", "available", "page", "freepage", "virtual", "freevirtual", "extended")]
            data = Status()
            data.length = ctypes.sizeof(data)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(data)):
                total, available = data.physical, data.available
        elif platform.system() == "Darwin":
            total = int(subprocess.check_output(
                ["/usr/sbin/sysctl", "-n", "hw.memsize"], timeout=3, stderr=subprocess.DEVNULL))
        elif platform.system() == "Linux":
            with open("/proc/meminfo", encoding="ascii") as handle:
                info = {x.split(":")[0]: int(x.split()[1])*1024 for x in handle
                        if x.startswith(("MemTotal:", "MemAvailable:"))}
            total, available = info.get("MemTotal"), info.get("MemAvailable")
            limit = read_number("/sys/fs/cgroup/memory.max")
            current = read_number("/sys/fs/cgroup/memory.current")
            if limit:
                total = min(limit, total) if total else limit
                if current is not None:
                    free = max(0, limit-current)
                    available = min(free, available) if available is not None else free
    except (OSError, ValueError, AttributeError, IndexError, subprocess.SubprocessError):
        pass
    return tuple(round(x/GIB, 2) if x is not None else None for x in (total, available))


def linked(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def inspect_project(root, cap=2500):
    """Count names only. Skip symlinks, junctions and build output."""
    counts = Counter()
    stack = [(root, 0)]
    visited = errors = 0
    truncated = False
    while stack and visited < cap:
        path, depth = stack.pop()
        try:
            if linked(path.lstat()):
                continue
            with os.scandir(path) as stream:
                entries = sorted(islice(stream, cap-visited+1), key=lambda x: x.name.casefold())
            for entry in entries:
                if visited == cap:
                    truncated = True
                    break
                visited += 1
                name = entry.name.casefold()
                if name.startswith(".") or name in SKIP:
                    continue
                try:
                    meta = entry.stat(follow_symlinks=False)
                    if linked(meta):
                        continue
                    if stat.S_ISDIR(meta.st_mode):
                        if depth < 4:
                            stack.append((Path(entry.path), depth+1))
                        else:
                            truncated = True
                    elif stat.S_ISREG(meta.st_mode):
                        kind = MANIFEST.get(name) or EXT.get(Path(name).suffix)
                        if kind:
                            counts[kind] += 1
                except OSError:
                    errors += 1
        except OSError:
            errors += 1
    return {"signals": dict(sorted(counts.items())), "partial": bool(stack or truncated or errors),
            "entries_seen": visited, "unreadable": errors}


def hints(signals, tools, available):
    result = []
    if available is None:
        result.append("Запас ОЗУ неизвестен. Проверь нагрузку перед запуском языкового сервера.")
    elif available < 3:
        result.append("Сейчас мало свободной памяти. Начни с разовых команд, повтори замер позже.")
    if "git" in tools or "rg" in tools:
        result.append("Для обычного поиска сначала проверь " + ("rg." if "rg" in tools else "git grep."))
    if any(key in signals for key in ("logs", "xml", "csv", "json")):
        result.append("Разбери данные парсером и сверь редкие записи с оригиналом.")
    if "dll" in signals or "dotnet" in signals:
        result.append("Для C# проверь сборку и переходы по ссылкам. " +
                      ("ilspycmd найден в PATH." if "ilspycmd" in tools else
                       "ILSpy уместен только для разрешённых .NET DLL без исходников."))
    if "web" in signals:
        result.append("Для интерфейса проверь действия в браузере, клавиатуру и отмену.")
    if any(key in signals for key in ("python", "rust", "web", "dotnet")):
        result.append("При частом рефакторинге сравни текущую навигацию с языковым сервером.")
    result.append("Подумай, какие задачи повторяются чаще всего. Сначала попробуй то, что уже установлено.")
    return result


def allowed_root(path):
    item = Path(path).expanduser()
    if linked(item.lstat()):
        raise ValueError
    root = item.resolve(strict=True)
    if root == Path.home().resolve() or root.parent == root or not root.is_dir():
        raise ValueError
    return root


def main():
    parser = argparse.ArgumentParser(description="Проверь компьютер или один проект без изменения настроек.")
    parser.add_argument("--global", action="store_true", dest="global_only",
                        help="Проверить компьютер, не просматривая папки проектов")
    parser.add_argument("project", nargs="?", help="Папка одного проекта")
    args = parser.parse_args()
    if args.global_only and args.project is not None:
        parser.error("Выберите либо --global, либо папку проекта.")
    global_only = args.project is None
    if global_only:
        root = Path.home()
        project = {"signals": {}, "entries_seen": 0, "unreadable": 0, "partial": False}
    else:
        try:
            root = allowed_root(args.project)
        except (ValueError, RuntimeError, OSError):
            parser.error("Выберите папку проекта. Корень диска, домашний каталог и ссылки не подходят.")
        project = inspect_project(root)
    try:
        free = round(shutil.disk_usage(root).free/GIB, 1)
    except OSError:
        free = None
    system = platform.system()
    total, available = memory()
    tools = [t for t in COMMANDS if shutil.which(t)]
    result = {"scope": "global" if global_only else "project",
              "project_scanned": not global_only,
              "system": system, "arch": platform.machine(),
              "wsl": system == "Linux" and "microsoft" in platform.release().lower(),
              "logical_cpu_os": os.cpu_count(), "memory_gib": total,
              "available_estimate_gib": available, "disk_free_gib": free,
              "commands_on_path_not_tested": tools, **project,
              "ideas": hints(project["signals"], tools, available)}
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
