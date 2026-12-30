"""Check skill discovery in two disposable repositories. Never start a model."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import threading
import traceback
import time

ROOT = Path(__file__).resolve().parents[1]
# Use the same CLI lookup and isolated environment as the MCP scope check, even with -I.
scope = runpy.run_path(str(ROOT / "tools/check_scope.py"))
CheckError = scope["CheckError"]


def catalog(cli, projects, env):
    """Query a fresh local client. No thread, turn, account or trust requests."""
    requests = [
        dict(id=1, method="initialize", params={"clientInfo": {"name": "fit_check", "version": "1"}}),
        dict(method="initialized"),
        dict(id=2, method="skills/list", params={"cwds": list(map(str, projects)), "forceReload": True}),
    ]
    with subprocess.Popen([cli, "app-server", "--listen", "stdio://"], cwd=projects[0].parent,
                          env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as child:
        timer = threading.Timer(20, child.kill)
        timer.start()
        try:
            # Keep stdin open until the reply. The server stops on end-of-file.
            child.stdin.write(b"".join(json.dumps(m).encode() + b"\n" for m in requests))
            child.stdin.flush()
            for line in child.stdout:
                message = json.loads(line)
                if message.get("id") == 2:
                    return message["result"]["data"]
            raise CheckError("catalog_unavailable")
        finally:
            child.stdin.close()
            child.wait()
            timer.cancel()


def check(cli, projects, env, expected, report):
    report["stage"] = "catalog"
    entries = catalog(cli, projects, env)
    report["stage"] = "metadata"
    if len(entries) != 2 or {Path(x["cwd"]) for x in entries} != set(projects):
        raise CheckError("projects_mismatch")
    for entry in entries:
        found = [s for s in entry["skills"] if s["name"].startswith("codex-fit-")]
        wanted = expected[Path(entry["cwd"])]
        if entry["errors"] or len(found) != len(wanted) or {s["name"] for s in found} != set(wanted):
            # Report counts only. Avoid revealing the names of other installed skills.
            names = {s["name"] for s in found}
            report["missing"] = {level: sum(name not in names and spec[1] == level
                                           for name, spec in wanted.items()) for level in ("user", "repo")}
            report["unexpected"] = len(names - set(wanted))
            report["catalog_errors"] = len(entry["errors"])
            raise CheckError("visibility_mismatch")
        for skill in found:
            path, level, summary = wanted[skill["name"]]
            if (skill["enabled"] is not True or skill["scope"] != level
                    or skill["description"] != summary or not path.samefile(skill["path"])):
                raise CheckError("metadata_mismatch")
        report["checks"] += 1


def windows_home(opt_in):
    # Codex on Windows uses the OS profile folder even after USERPROFILE is
    # changed. Limit this test to a fresh GitHub-hosted VM, never a user's PC.
    if not opt_in:
        raise CheckError("windows_requires_disposable_runner")
    if (os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_OS") != "Windows"
            or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted"):
        raise CheckError("disposable_runner_required")
    try:
        profile = Path.home()
    except RuntimeError:
        raise CheckError("unknown_runner_profile") from None
    if not profile.is_absolute() or os.path.lexists(profile / ".agents"):
        raise CheckError("disposable_profile_not_empty")
    return profile


def verify(root, report, hosted_windows=False):
    if any((folder / ".git").exists() for folder in root.parents):
        raise CheckError("temporary_directory_inside_project")
    home = root / "home"
    (home / ".codex").mkdir(parents=True)
    env = scope["environment"](root, home)
    if sys.platform == "win32":
        home = windows_home(hosted_windows)
        env.update(HOME=str(home), USERPROFILE=str(home))
    cli, git = map(scope["program"], ("codex", "git"))
    version = scope["invoke"]([cli, "--version"], root, env, "version").strip()
    match = re.fullmatch(rb"codex(?:-cli)? (\d{1,5}\.\d{1,5}\.\d{1,5}(?:-[a-z]+\.\d{1,5})?)", version)
    if not match:
        raise CheckError("version_unknown")
    report["version"] = match[1].decode("ascii")
    projects = a, b = (root / "project A", root / "project B")
    for folder in projects:
        scope["invoke"]([git, "init", "-q", "--template=", folder.name], root, env, "git")
    # Verify Python's actual home before invoking the CLI with --global.
    python = [sys.executable, "-I", "-B"]
    guard = "import sys,pathlib; sys.exit(not pathlib.Path.home().samefile(sys.argv[1]))"
    scope["invoke"]([*python, "-c", guard, str(home)], root, env, "home")
    # Exercise every registered recipe in each language, split across the three scopes.
    script = ROOT / "tools/recipes.py"
    installer = runpy.run_path(str(script))
    registered = list(installer["NAMES"])
    targets = {home: registered[::3], a: registered[1::3], b: registered[2::3]}

    def run(action, lang):
        report["stage"] = action + "_" + lang
        for target, keys in targets.items():
            where = ["--global"] if target == home else ["--project", str(target)]
            for start in range(0, len(keys), 3):
                scope["invoke"]([*python, str(script), action, "--lang", lang, *where,
                                 *keys[start:start + 3]], root, env, action)

    empty = {a: {}, b: {}}
    check(cli, projects, env, empty, report)
    for lang in ("ru", "en"):
        run("enable", lang)
        report["stage"] = "verify_files_" + lang
        expected = {a: {}, b: {}}
        for target, keys in targets.items():
            for key in keys:
                data = (ROOT / installer["source_path"](key, lang)).read_bytes()
                header = re.match(r"---\nname: (codex-fit-[a-z0-9-]+)\ndescription: ([^\n]+)\n---\n", data.decode())
                if not header:
                    raise CheckError("header_mismatch")
                name, summary = header.groups()
                path = target / ".agents" / "skills" / name / "SKILL.md"
                if path.read_bytes() != data:
                    raise CheckError("installed_copy_mismatch")
                for folder in projects if target == home else [target]:
                    expected[folder][name] = (path, "user" if target == home else "repo", summary)
        check(cli, projects, env, expected, report)
        report[lang] = {"A": sorted(expected[a]), "B": sorted(expected[b])}
        run("undo", lang)
        if any(path.parent.exists() for group in expected.values() for path, _, _ in group.values()):
            raise CheckError("undo_mismatch")
        check(cli, projects, env, empty, report)
    report["stage"] = "cleanup"


def remove_fixture(directory):
    # A Windows helper may keep a handle after the CLI has closed stdio.
    # Retry only temporary locks, with a bounded wait and no delay on success.
    delays = iter((0.25, 0.75, 2, 5, 10))
    while True:
        try:
            shutil.rmtree(directory)
            return
        except PermissionError as error:
            delay = next(delays, None)
            if getattr(error, "winerror", None) not in (5, 32) or delay is None:
                raise
            time.sleep(delay)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--hosted-windows", action="store_true", help="Only for the disposable GitHub Windows VM")
    args = parser.parse_args()
    report = dict(version=None, discovery="unverified", checks=0, model_run=False)
    try:
        directory = tempfile.mkdtemp(prefix="fit-recipes-")
        try:
            verify(Path(directory).resolve(), report, args.hosted_windows)
        finally:
            try:
                remove_fixture(directory)
            except OSError:
                report["cleanup"] = "incomplete"
                if report.get("stage") == "cleanup":
                    raise
        report.pop("stage")
        report["discovery"] = "passed"
        code = 0
    except CheckError as error:
        report["reason"] = str(error)
        code = 1 if str(error).endswith("_mismatch") else 2
        if code == 1:
            report["discovery"] = "failed"
    except (OSError, KeyError, TypeError, ValueError, AttributeError, subprocess.SubprocessError) as error:
        # Keep CI useful on other operating systems without logging paths or skill text.
        report["reason"] = type(error).__name__
        report["lines"] = [line for frame, line in traceback.walk_tb(error.__traceback__)
                           if frame.f_code.co_filename == __file__]
        if isinstance(error, OSError):
            report["errno"] = getattr(error, "winerror", None) or error.errno
        code = 2
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
