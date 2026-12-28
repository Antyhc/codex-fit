"""Save a private, bounded Codex Fit snapshot. Never apply or undo settings."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import sys


def load_profile():
    # Support python -I without importing a project file named profile.
    spec = importlib.util.spec_from_file_location("fit_profile", Path(__file__).with_name("profile.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


profile = load_profile()
FORMAT = "codex-fit/snapshot/1"
LIMIT = 512


def digest(raw):
    return sha256(raw).hexdigest()


def read(path):
    state = profile.local_state(path)
    if state != "present":
        return state, None
    try:
        with path.open("rb") as stream:
            raw = stream.read(profile.MAX_INPUT + 1)
        if len(raw) > profile.MAX_INPUT:
            return "too_large", None
        return digest(raw), raw.decode("utf-8-sig")
    except (OSError, UnicodeError):
        return "unavailable", None


def registrations(text):
    """Report only positions. Compare complete enabled definitions in memory."""
    if profile.tomllib is None or text is None:
        return None
    try:
        entries = profile.tomllib.loads(text).get("mcp_servers", {})
        if not isinstance(entries, dict) or len(entries) > LIMIT:
            return None
        groups = {}
        enabled = 0
        for position, entry in enumerate(entries.values(), start=1):
            if not isinstance(entry, dict) or type(entry.get("enabled", True)) is not bool:
                return None
            if not entry.get("enabled", True):
                continue
            enabled += 1
            targets = [entry[k] for k in ("command", "url") if k in entry]
            if len(targets) != 1 or not isinstance(targets[0], str) or not targets[0].strip():
                return None
            settings = {k: v for k, v in entry.items() if k != "enabled"}
            key = json.dumps(settings, sort_keys=True, allow_nan=False)
            groups.setdefault(key, []).append(position)
        return {"enabled": enabled, "disabled": len(entries) - enabled,
                "duplicates": [ids for ids in groups.values() if len(ids) > 1]}
    except (TypeError, ValueError, RecursionError, OverflowError):
        return None


def skill_count(path):
    result = profile.skill_files(path)
    if result["status"] == "missing":
        return 0
    return result.get("files") if result["status"] == "ok" else None


def capture(root, project=False, check_version=False):
    if project and check_version:
        raise ValueError
    system = platform.system()
    place = os.path.normcase(str(root))
    commands = [tool for tool in profile.COMMANDS if shutil.which(tool)]
    config = root / ".codex/config.toml" if project else root / "config.toml"
    files = {}
    candidate = None
    for name in profile.RULES:
        files[name], contents = read(root / name)
        if candidate is None and files[name] != "missing":
            if contents is None:
                candidate = "unknown"
            elif contents.strip():
                candidate = name
    files["config.toml"], text = read(config)
    skills = {"project": skill_count(root / ".agents/skills")} if project else {
        "profile": skill_count(root / "skills"), "user": skill_count(Path.home() / ".agents/skills")}
    version = profile.probe_cli(version_only=True)[0]["version"] if check_version else None
    return {
        "format": FORMAT,
        "scope": "project" if project else "global",
        "location": digest(os.fsencode(place)),
        "system": "WSL" if profile.is_wsl(system) else system if system in ("Windows", "Darwin", "Linux") else "other",
        "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "version": version,
        "commands": commands,
        "files": files,
        "candidate": candidate,
        "mcp": registrations(text),
        "skills": skills,
    }


def save_new(target, root, data):
    if (not target.name.endswith(".local.json") or ":" in target.name
            or profile.local_state(target.parent, directory=True) != "present"
            or target.parent.resolve().is_relative_to(root.resolve())
            or profile.local_state(target) != "missing"):
        raise ValueError
    payload = (json.dumps(data, indent=2, ensure_ascii=True) + "\n").encode()
    # Do not truncate files, including when a name appears between checks.
    with open(target, "xb", opener=private_open) as handle:
        handle.write(payload)


def private_open(name, flags):
    return os.open(name, flags, 0o600)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("output", help="New *.local.json file outside the selected folder")
    parser.add_argument("--project", help="One project root only. Defaults to the user profile.")
    parser.add_argument("--check-version", action="store_true", help="Run trusted codex --version (profile only)")
    args = parser.parse_args()
    project = args.project is not None
    if project and args.check_version:
        parser.error("--check-version is only available for the user profile.")
    try:
        personal = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        if project:
            if not args.project:
                raise ValueError
            root = profile.allowed_root(args.project)
        else:
            root = personal
            if profile.local_state(root, directory=True) not in ("present", "missing"):
                raise ValueError
        target = Path(args.output).expanduser().absolute()
        if target.is_relative_to(Path.home() / ".codex") or target.is_relative_to(personal):
            raise ValueError
        data = capture(root, project, args.check_version)
        save_new(target, root, data)
    except (RuntimeError, ValueError, OSError):
        parser.error("Use a new *.local.json in an existing private folder outside the selected profile or project. "
                     "Check permissions and avoid links, network paths and '..'.")
    print("Snapshot saved. Keep it private. / Снимок сохранён. Не пересылайте его.")
    if args.check_version and data["version"] is None:
        print("CLI version unavailable. / Версия CLI не подтверждена.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
