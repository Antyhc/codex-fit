"""Verify local CLI scope in two temporary repositories. No model or install."""
import argparse
import io
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch


class CheckError(Exception):
    """Fixed labels only. Never include a path, CLI output or command line."""


def program(name):
    path = shutil.which(name)
    if not path or not Path(path).is_absolute():
        raise CheckError(name + "_unavailable")
    return path


def environment(root, home):
    env = {k: os.environ[k] for k in ("PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC")
           if k in os.environ}
    for key in ("APPDATA", "LOCALAPPDATA", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
        folder = home / key
        folder.mkdir()
        env[key] = str(folder)
    env.update(HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"),
               TEMP=str(root), TMP=str(root), TMPDIR=str(root), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0", CI="true")
    return env


def invoke(args, directory, env, stage):
    result = subprocess.run(args, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=15)
    if result.returncode:
        if stage == "prompt" and b"fs sandbox helper failed" in result.stderr:
            raise CheckError("sandbox_helper_unavailable")
        raise CheckError(stage + "_unavailable")
    if len(result.stdout) > 1024**2:
        raise CheckError(stage + "_too_large")
    return result.stdout


def check_input(cli, projects, env, lib):
    # A and B have different rules. Require positive evidence in both, so an
    # empty response for the control cannot stand in for correct separation.
    markers = ["Fit sample " + secrets.token_hex(8) + "." for _ in range(3)]
    invoke([cli, "debug", "prompt-input", "--help"], projects[0], env, "prompt_help")
    for folder, marker in zip([Path(env["CODEX_HOME"]), *projects], markers):
        with (folder / "AGENTS.md").open("x", encoding="utf-8") as handle:
            handle.write(marker + "\n")
    for i, folder in enumerate(projects):
        raw = invoke([cli, "debug", "prompt-input"], folder, env, "prompt")
        evidence = [lib["prompt_evidence"](io.BytesIO(raw), marker) for marker in markers]
        if not set(evidence) <= {"text_match", "no_exact_match"}:
            raise CheckError("prompt_shape_unknown")
        if evidence[0] != "text_match" or evidence[1+i] != "text_match" or markers[2-i].encode() in raw:
            raise CheckError("prompt_mismatch")
    return "matched_both"


def verify(root, report, want_input):
    if any((folder / ".git").exists() for folder in root.parents):
        raise CheckError("temporary_directory_inside_project")
    home = root / "home"
    profile = home / ".codex"
    profile.mkdir(parents=True)
    env = environment(root, home)
    cli = program("codex")
    version = invoke([cli, "--version"], root, env, "version").strip()
    match = re.fullmatch(rb"codex(?:-cli)? (\d{1,5}\.\d{1,5}\.\d{1,5}(?:-[a-z]+\.\d{1,5})?)", version)
    if not match:
        raise CheckError("version_unknown")
    report["version"] = match[1].decode("ascii")
    git = program("git")
    lib = runpy.run_path(str(Path(__file__).with_name("profile.py")))
    if lib["tomllib"] is None:
        raise CheckError("toml_unavailable")
    projects = [root / "project A", root / "project B"]
    for folder in projects:
        invoke([git, "init", "-q", "--template=", folder.name], root, env, "git")
    local = projects[0] / ".codex" / "config.toml"
    local.parent.mkdir()
    common = profile / "config.toml"
    trust = "".join(f'[projects.{json.dumps(str(folder), ensure_ascii=False)}]\ntrust_level="trusted"\n'
                    for folder in projects)
    common.write_bytes(trust.encode())
    local.write_bytes(b"# Keep this pre-existing project comment.\n")
    files = {"global": common, "project": local}
    originals = {k: path.read_bytes() for k, path in files.items()}
    blocks = {k: f'[mcp_servers.fit_{k}]\ncommand = "fit-disabled-only"\nenabled = false\n'.encode()
              for k in files}
    active = set()
    # Undo the combined state in both orders. Edit only the target file per step.
    for step in (None, "global", "project", "global", "project", "project", "global", "project", "global"):
        if step:
            before = originals[step] + (blocks[step] if step in active else b"")
            if files[step].read_bytes() != before:
                raise CheckError("unexpected_edit")
            active.symmetric_difference_update({step})
            files[step].write_bytes(originals[step] + (blocks[step] if step in active else b""))
        for i, folder in enumerate(projects):
            expected = {"fit_" + k for k in active if not i or k == "global"}
            raw = invoke([cli, "mcp", "list", "--json"], folder, env, "mcp_list")
            servers = json.loads(raw)
            if not isinstance(servers, list) or not all(isinstance(s, dict) for s in servers):
                raise CheckError("mcp_shape_unknown")
            if report["checks"] == 0 and servers:
                raise CheckError("unexpected_baseline")
            if (len(servers) != len(expected) or any(s.get("enabled") is not False for s in servers)
                    or {s.get("name") for s in servers} != expected):
                raise CheckError("scope_mismatch")
            # codex_inventory also checks CODEX_HOME in the Python process.
            with patch.dict(os.environ, env, clear=True):
                info = lib["codex_inventory"](home, io.BytesIO(raw), "fit_project")
            wanted = "disabled" if "fit_project" in expected else "not_listed"
            if (info["cli_mcp"] != dict(status="ok", disabled=len(expected), enabled=0, requested_server=wanted)
                    or info["config"].get("mcp") != dict(status="ok", disabled=int("global" in active),
                                                        enabled=0, requested_server="not_listed")
                    or info["session_verified"] is not False):
                raise CheckError("inventory_mismatch")
            report["checks"] += 1
    if active or any(path.read_bytes() != originals[k] for k, path in files.items()):
        raise CheckError("rollback_mismatch")
    report["scope"] = "passed"
    if want_input:
        report["prompt_input"] = "inconclusive"
        report["prompt_input"] = check_input(cli, projects, env, lib)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check-input", action="store_true", help="Also inspect synthetic debug prompt inputs")
    args = parser.parse_args()
    report = dict(version=None, scope="unverified", checks=0, prompt_input="not_checked", model_run=False)
    try:
        with tempfile.TemporaryDirectory(prefix="fit-scope-") as directory:
            verify(Path(directory).resolve(), report, args.check_input)
        code = 0
    except CheckError as error:
        reason = str(error)
        report["reason"] = reason
        code = 1 if reason.endswith("_mismatch") or reason == "unexpected_edit" else 2
        if code == 1:
            report["prompt_input" if reason == "prompt_mismatch" else "scope"] = "failed"
    except (OSError, ValueError, TypeError, RecursionError, subprocess.SubprocessError):
        report["reason"] = "command_file_or_format_error"
        code = 2
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
