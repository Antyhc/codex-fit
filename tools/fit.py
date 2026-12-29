"""Codex Fit 2.1. Project-only preparation before the first model turn."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import stat
import subprocess
import sys
import tempfile
import threading

SCRIPT = Path(__file__).resolve()
TOOLS = SCRIPT.parent
FILES = ("fit.py", "prepare.py", "logs.py", "search.py", "precommit.py", "dev.py")
USAGE = "fit [ru|en] logs app.jsonl | fit [ru|en] search retry.limit src | fit [ru|en] precommit | fit [ru|en] dev file.py [symbol]"
MAX_EVENT = 1024 * 1024


def regular(path, directory=False):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Refusing a link or reparse point.")
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError("Expected a directory.")
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("Expected an unlinked regular file.")


def fingerprint():
    digest = hashlib.sha256()
    for name in FILES:
        path = TOOLS / name
        regular(path)
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def scope(root):
    return hashlib.sha256(os.fsencode(os.path.normcase(str(root.resolve())))).hexdigest()


def operand(value):
    return (len(value) <= 256 and all(re.fullmatch(r"[\w][\w.-]*", part)
            and not part.endswith(".") and not re.fullmatch(r"(?i)(?:con|nul|prn|aux|com[0-9]|lpt[0-9])(?:\..*)?", part)
            for part in value.split("/")))


def parse(text):
    first, _, question = text.partition("\n")
    parts = first.split()
    if not parts or parts.pop(0) != "fit":
        return None
    lang = parts.pop(0) if parts and parts[0] in ("ru", "en") else "en"
    task = parts.pop(0) if parts else ""
    if task == "dev":
        if (len(parts) not in (1, 2) or not operand(parts[0]) or not parts[0].endswith(".py")
                or (len(parts) == 2 and not all(s.isidentifier() for s in parts[1].split(".")))):
            raise ValueError(USAGE)
        return task, parts, lang, question.strip()
    if (len(parts) != {"logs": 1, "search": 2, "precommit": 0}.get(task)
            or not all(operand(arg) for arg in parts)
            or (task == "logs" and not parts[0].endswith(".jsonl"))):
        raise ValueError(USAGE)
    return task, parts, lang, bool(question.strip())


def prepare(request):
    task, args, lang, custom = request
    if task == "dev":
        # Source and user text must never be copied into developer instructions.
        dev = runpy.run_path(str(TOOLS / "dev.py"))
        symbol = args[1] if len(args) == 2 else None
        try:
            spans = dev["inspect_file"](args[0], custom, symbol)[2]
        except (SyntaxError, OverflowError) as exc:
            raise ValueError("Check Python syntax or use a manual range.") from exc
        return dev["instructions"](spans, lang == "ru")
    tool = runpy.run_path(str(TOOLS / "prepare.py"))
    data = tool["collect"](task, args)
    prompt, _ = tool["render"](task, data, lang)
    guide, question, facts = prompt.decode().split("\n", 2)
    if custom:
        question = ("Ответь на вопрос пользователя по сводке." if lang == "ru"
                    else "Answer the user's question from this summary.")
    return guide + "\n" + question + "\n" + facts


def respond(event, project, pin):
    if not isinstance(event, dict) or event.get("hook_event_name") != "UserPromptSubmit":
        return {}
    prompt = event.get("prompt")
    if not isinstance(prompt, str) or not re.match(r"^fit(?:[ \t]|$)", prompt):
        return {}
    try:
        root = Path.cwd()
        if (scope(root) != project or not isinstance(event.get("cwd"), str)
                or Path(event["cwd"]).resolve() != root.resolve() or fingerprint() != pin):
            raise ValueError
        regular(root / ".git", True)
        result = prepare(parse(prompt))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return {"decision": "block", "reason": "Codex Fit: check project root, setup and input. " + USAGE}
    # Only fixed instructions, aliases and integers enter developer context.
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": result}}


def definition(root, pin):
    args = [sys.executable, "-I", "-B", str(SCRIPT), "hook", scope(root), pin]
    if os.name == "nt":
        if any(re.search(r"""["'%!&|<>^$\x00-\x1f]""", arg) or chr(96) in arg for arg in args):
            raise ValueError("Choose a simple absolute path for Python and Codex Fit.")
        command = subprocess.list2cmdline(args)
    else:
        command = shlex.join(args)
    handler = {"type": "command", "command": command, "timeout": 90}
    return {"hooks": {"UserPromptSubmit": [{"hooks": [handler]}]}}


def encoded(root, pin):
    return (json.dumps(definition(root, pin), indent=2) + "\n").encode()


def manage(action, cli=None):
    root = Path.cwd()
    regular(root / ".git", True)
    folder = root / ".codex"
    target = folder / "hooks.json"
    if os.path.lexists(folder):
        regular(folder, True)
    pin = fingerprint()
    content = encoded(root, pin)
    if os.path.lexists(target):
        regular(target)
        if target.stat().st_size > 16384:
            raise ValueError("Existing hooks unchanged. Review .codex/hooks.json.")
        current = target.read_bytes()
        previous = re.search(rb" ([a-f0-9]{64})\x22,", current)
        if not previous or current != encoded(root, previous[1].decode()):
            raise ValueError("Other or edited hooks present. Nothing changed.")
        if action == "undo":
            target.unlink()
            print("Removed only the matching project hooks.json.")
        elif current != content:
            raise ValueError("Tools changed. Review, undo and enable again.")
        elif cli:
            trust = trust_status(cli, root)
            print("Definition matches. Codex project hook trust: " + trust)
            if trust != "trusted":
                raise ValueError("Check the exact project command and confirm trust in /hooks.")
        else:
            print("Definition matches. Check trust with /hooks in a new local session.")
        return
    if action in ("status", "undo"):
        if cli:
            raise ValueError("No project hooks.json. Check the installation first.")
        print("No project hooks.json.")
        return
    print(target)
    print(content.decode(), end="")
    if action == "enable":
        folder.mkdir(exist_ok=True)
        regular(folder, True)
        with target.open("xb") as out:
            out.write(content)
        print("Project only. Review in /hooks before use. Keep this machine-specific file out of Git.")
    else:
        print("Preview only. Review the six local scripts and the project before enabling.")


def trust_status(cli, root):
    """Read the selected project's hook inventory. Never change trust or send a prompt."""
    proc = subprocess.Popen([cli, "app-server", "--listen", "stdio://"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    timer = threading.Timer(15, proc.kill)

    def send(method, params, number=None):
        msg = dict(method=method, params=params)
        if number is not None:
            msg["id"] = number
        proc.stdin.write(json.dumps(msg).encode() + b"\n")
        proc.stdin.flush()
        if number is None:
            return
        for line in proc.stdout:
            response = json.loads(line)
            if response.get("id") == number:
                return response["result"]
        raise ValueError

    timer.start()
    try:
        send("initialize", dict(clientInfo=dict(name="fit_status", title="Codex Fit", version="2.1.0"),
                                capabilities=dict(experimentalApi=True)), 1)
        send("initialized", {})
        result = send("hooks/list", dict(cwds=[str(root)]), 2)
        return inventory(result, root)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return "unknown"
    finally:
        timer.cancel()
        try:
            proc.stdin.close()
            proc.wait(timeout=2)
        except (OSError, subprocess.TimeoutExpired):
            proc.kill()
            proc.wait()
        proc.stdout.close()


def inventory(result, root):
    matches = [h for entry in result["data"] if Path(entry["cwd"]) == root and not entry.get("errors")
               for h in entry["hooks"] if h.get("source") == "project" and h.get("eventName") == "userPromptSubmit"
               and h.get("sourcePath") and Path(h["sourcePath"]) == root / ".codex/hooks.json"]
    if len(matches) != 1:
        return "unknown"
    hook = matches[0]
    if not hook.get("enabled"):
        return "disabled"
    status = hook.get("trustStatus")
    return status if status in ("trusted", "untrusted", "modified") else "unknown"


def executable(path):
    if path:
        cli = Path(path)
        if not cli.is_absolute() or not cli.is_file() or (os.name == "nt" and cli.suffix.lower() != ".exe"):
            raise ValueError("Specify an absolute path to the Codex executable.")
        return cli
    name = "codex.exe" if os.name == "nt" else "codex"
    for folder in map(Path, os.get_exec_path()):
        if folder.is_absolute() and folder.resolve() != Path.cwd() and (folder / name).is_file():
            return folder / name
    raise ValueError("Codex not on PATH. Supply --codex with its absolute path.")


def ask(text, cli):
    request = parse(text)
    if not request or request[0] == 'dev' or request[3]:
        raise ValueError("Use one fit line. This shortcut sends only the prepared prompt.")
    prompt = prepare(request)
    with tempfile.TemporaryDirectory(prefix="fit-ask-") as temp:
        login = subprocess.run([cli, "login", "status"], cwd=temp, capture_output=True, timeout=20)
        if login.returncode or b"Logged in using ChatGPT" not in login.stdout + login.stderr:
            raise ValueError("Use an existing ChatGPT login.")
        cmd = [cli, "--no-daemon", "-a", "never", "exec", "--ephemeral", "--ignore-user-config",
               "--skip-git-repo-check", "-s", "read-only", "--json", "-c", 'web_search="disabled"',
               "-c", "features.shell_tool=false", "-c", "features.hooks=false"]
        if os.name == "nt":
            import tomllib
            home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
            mode = tomllib.loads((home / "config.toml").read_text(encoding="utf-8-sig")).get("windows", {}).get("sandbox")
            if mode not in ("unelevated", "elevated"):
                raise ValueError("Check your existing Windows sandbox mode.")
            cmd.extend(["-c", f'windows.sandbox="{mode}"'])
        proc = subprocess.run([*cmd, "-"], input=prompt.encode(), capture_output=True, cwd=temp, timeout=180)
    if proc.returncode:
        raise ValueError("Codex session failed. Check CLI compatibility and login. No automatic retry.")
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    items = [e["item"] for e in events if e.get("type") == "item.completed"]
    answers = [i["text"] for i in items if i["type"] == "agent_message"]
    if not answers or events[-1]["type"] != "turn.completed" or any(
            i["type"] not in ("agent_message", "reasoning") for i in items):
        raise ValueError("Missing answer or unexpected tool activity. No automatic retry.")
    return answers[-1]


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "hook":
        try:
            raw = sys.stdin.buffer.read(MAX_EVENT + 1)
            event = json.loads(raw) if len(raw) <= MAX_EVENT else {}
            print(json.dumps(respond(event, *sys.argv[2:])))
        except (ValueError, RecursionError, OSError):
            print("{}")
        return
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("plan", "enable", "status", "undo", "preview", "ask"),
                        nargs="?", default="plan")
    parser.add_argument("request", nargs="?", help=USAGE)
    parser.add_argument("--codex", help="Absolute CLI path for ask or to check hook trust with status")
    opt = parser.parse_args()
    if opt.codex and opt.action not in ("ask", "status"):
        parser.error("--codex is only valid for ask or status.")
    try:
        if opt.action in ("ask", "preview"):
            if not opt.request or not parse(opt.request):
                parser.error(USAGE)
            if opt.action == "ask" and parse(opt.request)[0] == "dev":
                parser.error("Use dev in a project chat or preview. ask has no editing tools.")
            result = ask(opt.request, executable(opt.codex)) if opt.action == "ask" else prepare(parse(opt.request))
            sys.stdout.buffer.write((result.rstrip() + "\n").encode())
        elif opt.request:
            parser.error("Unexpected request.")
        else:
            manage(opt.action, executable(opt.codex) if opt.codex else None)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Codex Fit: {exc}")


if __name__ == "__main__":
    main()
