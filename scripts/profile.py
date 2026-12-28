"""Codex Fit: read-only local hints. Python 3.10+, optional Tomli on 3.10."""
import argparse
import ctypes
import io
import json
import re
import tempfile
import sys
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
from collections import Counter
from itertools import islice

try:
    import tomllib
except ImportError:  # Python 3.10
    tomllib = None
    if sys.flags.isolated:  # Never import the backport from a project directory.
        try:
            import tomli as tomllib
        except ImportError:
            pass

GIB = 1024**3
SKIP = {"node_modules", "vendor", "target", "obj", "bin", "out", "build",
        "dist", "packages", "venv", "__pycache__", "coverage"}
EXT = {".cs": "dotnet", ".csproj": "dotnet", ".sln": "dotnet", ".dll": "dll",
       ".py": "python", ".pyi": "python", ".ts": "web", ".tsx": "web",
       ".js": "web", ".jsx": "web", ".html": "web", ".css": "web",
       ".mjs": "web", ".cjs": "web", ".mts": "web", ".cts": "web",
       ".vue": "web", ".svelte": "web",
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


# Keep local profile data in memory. Emit only states, counts and fixed labels.
MAX_INPUT = 1024 * 1024
RULES = ("AGENTS.override.md", "AGENTS.md")


def local_state(path, directory=False):
    """Do not deliberately follow links or Windows reparse points."""
    if not path.is_absolute() or ".." in path.parts or path.drive.startswith("\\\\"):
        return "skipped"
    try:
        for folder in reversed(path.parents):
            if linked(folder.lstat()):
                return "skipped"
        meta = path.lstat()
        wanted = stat.S_ISDIR if directory else stat.S_ISREG
        if linked(meta) or not wanted(meta.st_mode):
            return "skipped"
        return "present"
    except FileNotFoundError:
        return "missing"
    except OSError:
        return "unavailable"


def read_local(path):
    state = local_state(path)
    if state != "present":
        return state, None
    try:
        with path.open("rb") as stream:
            raw = stream.read(MAX_INPUT + 1)
        if len(raw) > MAX_INPUT:
            return "too_large", None
        return state, raw.decode("utf-8-sig")
    except (OSError, UnicodeError):
        return "unavailable", None


def stdin_json(stream):
    try:
        raw = stream.read(MAX_INPUT + 1)
        if len(raw) > MAX_INPUT:
            return "too_large", None
        return "ok", json.loads(raw.decode("utf-8-sig"))
    except (ValueError, OSError, RecursionError):
        return "invalid", None


def prompt_evidence(stream, candidate):
    """Match the full candidate within instruction blocks. Do not retain or print inputs."""
    if stream is None:
        return "not_checked"
    status, messages = stdin_json(stream)
    if status != "ok":
        return status
    if not candidate:
        return "no_candidate"
    if isinstance(messages, dict):
        messages = messages.get("input")
    if not isinstance(messages, list):
        return "unrecognized"
    recognized = False
    expected = candidate.replace("\r\n", "\n").strip()
    for message in messages:
        if not isinstance(message, dict) or message.get("role") != "user":
            continue
        parts = message.get("content")
        if not isinstance(parts, list):
            continue
        for part in parts:
            if not isinstance(part, dict) or part.get("type") != "input_text":
                continue
            text = part.get("text")
            if not isinstance(text, str) or not text.lstrip().startswith("# AGENTS.md"):
                continue
            _, start, block = text.partition("<INSTRUCTIONS>")
            block, end, _ = block.partition("</INSTRUCTIONS>")
            if start and end:
                recognized = True
                normalized = block.replace("\r\n", "\n").strip()
                if "\n" + expected + "\n" in "\n" + normalized + "\n":
                    return "text_match"
    return "no_exact_match" if recognized else "unrecognized"


def probe_cli(*, version_only=False):
    """Only for an explicitly requested check of the user's trusted local CLI."""
    status = {"version": None, "status": "unavailable"}
    exe = shutil.which("codex")
    if not exe or not Path(exe).is_absolute():
        return status, None
    home = os.environ.get("CODEX_HOME")
    if home and not Path(home).is_absolute():
        status["status"] = "relative_home"
        return status, None
    try:
        # Keep the working directory independent of the selected project.
        with tempfile.TemporaryDirectory() as cwd:
            if any((p / ".git").exists() for p in Path(cwd).resolve().parents):
                status["status"] = "temporary_directory_in_project"
                return status, None
            opts = dict(cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL, timeout=15, check=True)
            status["status"] = "version_unverified"
            raw = subprocess.run([exe, "--version"], **opts).stdout
            match = re.fullmatch(rb"codex(?:-cli)? (\d{1,5}\.\d{1,5}\.\d{1,5}(?:-[a-z]+\.\d{1,5})?)", raw.strip())
            if not match:
                return status, None
            status["version"] = match[1].decode("ascii")
            if version_only:
                status["status"] = "version_only"
                return status, None
            status["status"] = "prompt_unavailable"
            raw = subprocess.run([exe, "debug", "prompt-input"], **opts).stdout
            if len(raw) > MAX_INPUT:
                status["status"] = "too_large"
                return status, None
            status["status"] = "output_received"
            return status, io.BytesIO(raw)
    except (OSError, subprocess.SubprocessError):
        if status["status"] == "output_received":
            status["status"] = "cleanup_failed"
        return status, None


def guidance(root, prompt_stream=None):
    states = {}
    texts = {}
    for name in RULES:
        status, content = read_local(root / name)
        texts[name] = content
        states[name] = "empty" if status == "present" and not content.strip() else status
    candidate = None
    for name, state in states.items():
        if state not in ("missing", "empty"):
            candidate = name if state == "present" else "unknown"
            break
    shadowed = candidate == RULES[0] and states[RULES[1]] == "present"
    return {"files": states, "candidate": candidate,
            "candidate_source": "disk_only", "new_chat_loading": "unverified",
            "shadowed": RULES[1] if shadowed else None,
            "prompt_input": prompt_evidence(prompt_stream, texts.get(candidate)),
            "behavior": "not_checked"}


def ask_line(prompt):
    print(prompt, file=sys.stderr)
    return sys.stdin.readline(2049).strip()


def check_prefix(root, info):
    """Observe one existing, non-sensitive prefix. This is a manual observation, not proof of cause."""
    name = info["candidate"]
    if name not in RULES:
        return "no_candidate"
    status, original = read_local(root / name)
    if status != "present":
        return "inconclusive"
    marker = ask_line("Укажите уже заданное в правиле публичное начало ответа (6–100 символов). "
                      "Если такого правила нет, нажмите Enter. Не вводите секреты.")
    if not 6 <= len(marker) <= 100 or marker not in original:
        return "no_matching_rule"
    confirmed = ask_line("В новом чате того же профиля вне проектов задайте подходящий вопрос без "
                         "этой метки. Чат новый, без вызова инструментов и других подсказок? [да / нет]")
    if confirmed.casefold() not in {"да", "yes", "д", "y"}:
        return "inconclusive"
    line = ask_line("Введите только начало первой строки ответа без личных данных.")
    if (not line or len(line) > 2048 or guidance(root)["candidate"] != name
            or read_local(root / name) != (status, original)):
        return "inconclusive"
    return "observed_once" if line.startswith(marker) else "not_observed"


def mcp_counts(entries, requested=None):
    counts = {"enabled": 0, "disabled": 0}
    if requested:
        counts["requested_server"] = "not_listed"
    for name, entry in entries:
        if not isinstance(entry, dict) or type(entry.get("enabled", True)) is not bool:
            return {"status": "invalid"}
        status = "enabled" if entry.get("enabled", True) else "disabled"
        counts[status] += 1
        if requested and name == requested:
            if counts["requested_server"] != "not_listed":
                return {"status": "invalid"}
            counts["requested_server"] = status
    return {"status": "ok", **counts}


def config_summary(path, requested=None):
    if tomllib is None:
        status = local_state(path)
        return {"status": "requires_python_3_11" if status == "present" else status}
    status, content = read_local(path)
    if status != "present":
        return {"status": status}
    try:
        config = tomllib.loads(content)
    except (ValueError, RecursionError, OverflowError):
        return {"status": "invalid"}
    servers = config.get("mcp_servers", {})
    skills = config.get("skills", {})
    if not isinstance(servers, dict) or not isinstance(skills, dict):
        return {"status": "invalid"}
    overrides = skills.get("config", [])
    if not isinstance(overrides, list) or not all(isinstance(item, dict) for item in overrides):
        return {"status": "invalid"}
    return {"status": "ok", "parser": tomllib.__name__, "mcp": mcp_counts(servers.items(), requested),
            "disabled_skill_entries": sum(item.get("enabled") is False for item in overrides)}


def cli_summary(stream, requested=None):
    """Optional snapshot from codex mcp list --json. Never print raw CLI data."""
    if stream is None:
        return {"status": "not_requested"}
    status, servers = stdin_json(stream)
    if status != "ok":
        return {"status": status}
    if not isinstance(servers, list) or any(
            not isinstance(item, dict) or not isinstance(item.get("name"), str)
            or not item["name"] or "enabled" not in item for item in servers):
        return {"status": "invalid"}
    return mcp_counts(((item["name"], item) for item in servers), requested)


def skill_files(root, cap=512):
    """Bounded count of SKILL.md files. Never read or execute skill contents."""
    state = local_state(root, directory=True)
    if state != "present":
        return {"status": state}
    total = seen = 0
    partial = False
    stack = [(root, 0)]
    while stack:
        folder, depth = stack.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if seen >= cap:
                        return {"status": "partial", "files": total}
                    seen += 1
                    meta = entry.stat(follow_symlinks=False)
                    if linked(meta):
                        partial = True
                    elif stat.S_ISDIR(meta.st_mode):
                        if depth < 3:
                            stack.append((Path(entry.path), depth + 1))
                        else:
                            partial = True
                    elif entry.name == "SKILL.md" and stat.S_ISREG(meta.st_mode):
                        total += 1
        except OSError:
            partial = True
    return {"status": "partial" if partial else "ok", "files": total}


def codex_inventory(home, stream=None, requested=None, prompt_stream=None):
    custom = os.environ.get("CODEX_HOME")
    root = Path(custom) if custom else home / ".codex"
    return {
        "location": "CODEX_HOME" if custom else "default",
        "guidance": guidance(root, prompt_stream),
        "config": config_summary(root / "config.toml", requested),
        "skill_files": {"user": skill_files(home / ".agents/skills"),
                        "profile": skill_files(root / "skills")},
        "cli_mcp": cli_summary(stream, requested),
        "session_verified": False,
    }


def is_wsl(system):
    release = platform.release().casefold()
    return system == "Linux" and bool("microsoft" in release or "wsl" in release
                                       or os.environ.get("WSL_DISTRO_NAME") or os.environ.get("WSL_INTEROP"))


SERVER_PACKAGES = {"express", "koa", "fastify", "@nestjs/core", "@hapi/hapi", "hono"}
UI_PACKAGES = {"react-dom", "vue", "svelte", "@angular/core", "next", "nuxt"}
BROWSER_TESTS = {"@playwright/test", "playwright", "cypress"}
SCRIPT_LABELS = ("test", "test:unit", "test:e2e", "build", "lint")


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def invalid_number(_):
    raise ValueError


def package_summary(root):
    """Opt-in, one root file. Expose categories and known labels only, never commands."""
    status, text = read_local(root / "package.json")
    if status != "present":
        return {"status": status}
    try:
        data = json.loads(text, object_pairs_hook=unique_fields, parse_constant=invalid_number)
    except (ValueError, RecursionError):
        return {"status": "invalid"}
    if not isinstance(data, dict):
        return {"status": "invalid"}
    groups = [data.get(key, {}) for key in ("dependencies", "devDependencies", "scripts")]
    if any(not isinstance(group, dict) or
           any(not isinstance(value, str) for value in group.values()) for group in groups):
        return {"status": "invalid"}
    packages = {key for group in groups[:2] for key, value in group.items() if value.strip()}
    browser = bool(packages & BROWSER_TESTS)
    ui = bool(packages & UI_PACKAGES) or ("react" in packages and browser and "react-native" not in packages)
    return {"status": "ok", "server": bool(packages & SERVER_PACKAGES), "ui": ui,
            "browser_tests_declared": browser,
            "scripts_declared": [key for key in SCRIPT_LABELS if groups[2].get(key, "").strip()]}


def web_context(markers, package):
    evidence = set(markers)
    if package.get("server"):
        evidence.add("server_dependency")
    if package.get("ui"):
        evidence.add("ui_dependency")
    server = bool({"api_spec", "server_dependency"} & evidence)
    ui = bool({"ui_component", "ui_dependency"} & evidence)
    kind = "mixed" if server and ui else "server" if server else "ui" if ui else "unknown"
    return {"kind": kind, "evidence": sorted(evidence), "package_json": package}


def inspect_project(root, cap=2500, *, package_json=False):
    """Default to metadata. Only --package-json may read one project manifest."""
    counts = Counter()
    markers = set()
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
                        suffix = Path(name).suffix
                        if suffix in (".vue", ".svelte"):
                            markers.add("ui_component")
                        if name in ("openapi.yaml", "openapi.yml", "openapi.json"):
                            markers.add("api_spec")
                        kind = MANIFEST.get(name) or EXT.get(suffix)
                        if kind:
                            counts[kind] += 1
                except OSError:
                    errors += 1
        except OSError:
            errors += 1
    package = package_summary(root) if package_json else {"status": "not_requested"}
    return {"signals": dict(sorted(counts.items())), "partial": bool(stack or truncated or errors),
            "web_context": web_context(markers, package),
            "root_rule_files": {name: local_state(root / name) for name in RULES},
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
    if any(key in signals for key in ("python", "rust", "web", "dotnet")):
        result.append("При частом рефакторинге сравни текущую навигацию с языковым сервером.")
    result.append("Подумай, какие задачи повторяются чаще всего. Сначала попробуй то, что уже установлено.")
    return result


def suggestion(code, source, why, check):
    return {"id": code, "source": source, "why": why, "check": check}


def project_check(project):
    signals = project["signals"]
    context = project["web_context"]
    kind, package = context["kind"], context["package_json"]
    if kind == "mixed":
        return suggestion("choose_layer", "web_context.evidence",
                          "Есть признаки и сервера, и интерфейса.",
                          "Уточните, где виден сбой. Проверьте ответ API или действие на форме по отдельности.")
    if kind == "server":
        return suggestion("api", "web_context.evidence",
                          "Есть признаки серверной части или описание API.",
                          "Для одного запроса сверьте код ответа и поля данных. Добавьте пример с неверным вводом.")
    if kind == "ui":
        check = ("Сначала проверьте, покрыт ли сценарий существующим тестом. "
                 if package.get("browser_tests_declared") else "")
        return suggestion("ui", "web_context.evidence", "Есть признаки веб-интерфейса.",
                          check + "В браузере проверьте отправку формы, отмену и управление с клавиатуры.")
    if "dotnet" in signals:
        return suggestion("references", "signals.dotnet", "Найдены файлы .NET.",
                          "Сравните поиск ссылок и обычный поиск на методе с двумя перегрузками.")
    if "web" in signals or package["status"] == "ok":
        return suggestion("clarify", "web_context.kind",
                          "По доступным признакам назначение проекта неясно.",
                          "Уточните, с чем вы работаете. Это может быть сервер, интерфейс или скрипт.")
    if {"logs", "xml", "csv", "json"} & signals.keys():
        return suggestion("records", "signals", "Найдены файлы данных.",
                          "Сверьте сводку с несколькими исходными записями, включая редкую и последнюю.")
    if {"python", "rust"} & signals.keys():
        return suggestion("small_test", "signals", "Есть признаки Python или Rust.",
                          "Выберите один существующий тест и укажите крайний случай, который он должен поймать.")
    return suggestion("ask", "signals", "Недостаточно данных для подбора.",
                      "Опишите одну повторяющуюся задачу и ожидаемый результат.")


def compare_mcp(config, cli):
    """CLI scope can differ from user config. Equal counts cannot prove identity."""
    local = config.get("mcp", {})
    if cli["status"] == "not_requested":
        return "not_requested"
    if cli["status"] != "ok" or local.get("status") != "ok":
        return "inconclusive"
    if local.get("requested_server") != cli.get("requested_server"):
        return "server_differs"
    if any(local[key] != cli[key] for key in ("enabled", "disabled")):
        return "counts_differ"
    return "same_counts"


def profile_check(inventory):
    rules, config = inventory["guidance"], inventory["config"]
    comparison = inventory["mcp_comparison"]
    if config["status"] == "invalid" or config.get("mcp", {}).get("status") == "invalid":
        return suggestion("config", "codex.config", "Не удалось разобрать структуру настроек.",
                          "Проверьте синтаксис config.toml и формат записей MCP в выбранном профиле.")
    if rules["shadowed"]:
        return suggestion("override", "codex.guidance.shadowed", "В профиле два непустых файла правил.",
                          "Сверьте AGENTS.override.md с AGENTS.md. Проверьте ожидаемое правило в новом чате.")
    if comparison in ("server_differs", "counts_differ"):
        return suggestion("mcp", "codex.mcp_comparison",
                          "Состояние сервера различается." if comparison == "server_differs"
                          else "Числа регистраций MCP в профиле и CLI различаются.",
                          "Сверьте CODEX_HOME и папку запуска CLI. Повторите сравнение вне проекта.")
    if comparison == "inconclusive" or rules["candidate"] == "unknown" or config["status"] not in ("ok", "missing"):
        return suggestion("incomplete", "codex", "Часть сведений недоступна.",
                          "Проверьте статусы источников и доступ к профилю до изменения настроек.")
    return suggestion("verify", "codex.session_verified", "Работа инструментов в чате не подтверждена.",
                      "Выберите обычную задачу и проверьте в новом чате, какой инструмент сработал.")


def allowed_root(path):
    item = Path(path).expanduser()
    if local_state(item.absolute(), directory=True) != "present":
        raise ValueError
    root = item.resolve(strict=True)
    if root == Path.home().resolve() or root.parent == root or not root.is_dir():
        raise ValueError
    return root


def main():
    parser = argparse.ArgumentParser(description="Проверь компьютер или один проект без изменения настроек.",
                                     allow_abbrev=False)
    parser.add_argument("--global", action="store_true", dest="global_only",
                        help="Проверить компьютер, не просматривая папки проектов")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--mcp-stdin", action="store_true",
                        help="Сводка по JSON из codex mcp list --json для текущего каталога")
    inputs.add_argument("--prompt-stdin", action="store_true",
                        help="Сверить текст правил профиля с JSON от codex debug prompt-input")
    inputs.add_argument("--probe-cli", action="store_true",
                        help="Запустить доверенный codex --version и debug prompt-input во временной папке")
    inputs.add_argument("--check-prefix", action="store_true",
                        help="Вручную проверить одно существующее правило о начале ответа в новом чате")
    parser.add_argument("--check-mcp", metavar="NAME",
                        help="Проверить точное имя сервера в профиле и переданном снимке без вывода имени")
    parser.add_argument("--package-json", action="store_true",
                        help="Разрешить чтение корневого package.json выбранного проекта без запуска команд")
    parser.add_argument("project", nargs="?", help="Папка одного проекта")
    args = parser.parse_args()
    if args.project is not None and (args.global_only or args.mcp_stdin or args.prompt_stdin
                                     or args.probe_cli or args.check_prefix or args.check_mcp is not None):
        parser.error("Папка проекта несовместима с параметрами проверки профиля.")
    if args.check_mcp == "":
        parser.error("Укажите имя сервера.")
    global_only = args.project is None
    if global_only and args.package_json:
        parser.error("--package-json требует путь к одному проекту.")
    if global_only:
        root = Path.home()
        project = {"signals": {}, "entries_seen": 0, "unreadable": 0, "partial": False}
    else:
        try:
            root = allowed_root(args.project)
        except (ValueError, RuntimeError, OSError):
            parser.error("Выберите папку проекта без .. и ссылок. Домашняя папка и корень диска не подходят.")
        project = inspect_project(root, package_json=args.package_json)
    try:
        free = round(shutil.disk_usage(root).free/GIB, 1)
    except OSError:
        free = None
    system = platform.system()
    total, available = memory()
    tools = [t for t in COMMANDS if shutil.which(t)]
    wsl = is_wsl(system)
    warnings = []
    if system == "Windows" or wsl:
        warnings.append("Windows и WSL могут использовать разные CODEX_HOME, правила и команды. "
                        "Если используете обе среды, запустите profile.py отдельно в Windows и в WSL.")
    result = {"scope": "global" if global_only else "project",
              "project_scanned": not global_only,
              "system": system, "arch": platform.machine(),
              "wsl": wsl, "warnings": warnings,
              "logical_cpu_os": os.cpu_count(), "memory_gib": total,
              "available_estimate_gib": available, "disk_free_gib": free,
              "commands_on_path_not_tested": tools, **project,
              "ideas": hints(project["signals"], tools, available)}
    if global_only:
        prompt_stream = sys.stdin.buffer if args.prompt_stdin else None
        if args.probe_cli:
            probe, prompt_stream = probe_cli()
        inventory = codex_inventory(root, sys.stdin.buffer if args.mcp_stdin else None,
                                    args.check_mcp, prompt_stream)
        inventory["mcp_comparison"] = compare_mcp(inventory["config"], inventory["cli_mcp"])
        if inventory["mcp_comparison"] in ("server_differs", "counts_differ"):
            warnings.append("Снимки MCP различаются. CLI может учитывать дополнительные настройки проекта.")
        rules = inventory["guidance"]
        if args.probe_cli:
            inventory["cli_probe"] = probe
            if probe["version"] is None:
                warnings.append("Версия CLI не подтверждена. Остановитесь на отчёте без правок.")
        if rules["prompt_input"] == "text_match":
            warnings.append("Совпадение текста во входных данных CLI не подтверждает загрузку "
                            "в новом чате или в приложении Codex.")
        if args.check_prefix:
            custom = os.environ.get("CODEX_HOME")
            rules["behavior"] = check_prefix(Path(custom) if custom else root / ".codex", rules)
        if rules["shadowed"]:
            warnings.append("AGENTS.override.md имеет приоритет. Текст AGENTS.md в той же папке "
                            "может не попасть в новый чат. Сверьте выбранный файл.")
        if inventory["location"] == "CODEX_HOME":
            warnings.append("Задан CODEX_HOME. Сверьте его в этом терминале и клиенте Codex. "
                            "Они могут использовать разные профили.")
        if rules["behavior"] == "observed_once":
            warnings.append("Указанное начало ответа встретилось один раз по данным пользователя. "
                            "Источник правила и другие сеансы не подтверждены.")
        elif rules["behavior"] == "not_observed":
            warnings.append("Ожидаемое начало ответа не встретилось. Сверьте условия правила и профиль.")
        else:
            warnings.append("Срабатывание правил не подтверждено. present и candidate описывают только файлы на диске. "
                            "Для проверки используйте --check-prefix или сценарий из docs/session.md.")
        result["codex"] = inventory
        result["next_check"] = profile_check(inventory)
        if inventory["config"]["status"] == "requires_python_3_11":
            warnings.append("config.toml не разобран. Используйте Python 3.11+ или Python 3.10 "
                            "с уже установленным tomli в изолированном режиме (-I). "
                            "Для отдельной сверки MCP можно передать --mcp-stdin.")
        if (args.probe_cli or args.prompt_stdin) and inventory["guidance"]["prompt_input"] != "text_match":
            warnings.append("Совпадение текста правил не подтверждено. Проверьте версию CLI, "
                            "статус команды и выбранный профиль.")
        warnings.append("Файлы и записи MCP не гарантируют доступ в текущем чате. "
                        "В новом чате дайте задачу без подсказки и сравните с отдельной контрольной папкой.")
    else:
        result["next_check"] = project_check(project)
        if project["partial"]:
            warnings.append("Осмотр неполный. Проверьте вывод на нужной части проекта.")
        if all(state == "present" for state in project["root_rule_files"].values()):
            warnings.append("В корне есть оба файла правил. Непустой AGENTS.override.md может перекрыть "
                            "AGENTS.md. Содержимое и загрузка правил не проверялись.")
        if args.package_json and project["web_context"]["package_json"]["status"] != "ok":
            warnings.append("Не удалось проверить package.json. Вывод основан только на именах файлов.")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if sys.stdin is not None and not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding="utf-8-sig")
    sys.stdout.reconfigure(encoding="utf-8")
    main()
