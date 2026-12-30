"""Synthetic files only. No user profile, network or model calls."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import snapshot


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.profile = self.home / "Профиль private"
        self.project = self.home / "Проект private"
        self.project.mkdir()
        self.profile.mkdir()
        self.output = self.home / "test.local.json"
        config = patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                            CODEX_HOME=str(self.profile))
        config.start()
        self.addCleanup(config.stop)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-I", "-B", ROOT / "scripts/snapshot.py", *args],
                              cwd=self.home, capture_output=True, timeout=15)

    def test_hash_exact_bytes_and_no_content(self):
        raw = b"\xef\xbb\xbfprivate-rule\r\n"
        (self.profile / "AGENTS.md").write_bytes(raw)
        (self.profile / "AGENTS.override.md").write_text("   \n")
        (self.profile / "config.toml").write_text('[mcp_servers.private]\ncommand="private-token"')
        run = self.cli(self.output)
        self.assertEqual(run.returncode, 0, run.stderr)
        data = json.loads(self.output.read_bytes())
        self.assertRegex(data["time"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
        self.assertEqual(data["files"]["AGENTS.md"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(data["candidate"], "AGENTS.md")
        self.assertIsNone(data["version"])
        for word in (b"private-rule", b"private-token", self.home.name.encode(), b"private]"):
            self.assertNotIn(word, self.output.read_bytes()+run.stdout+run.stderr)
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(self.output.stat().st_mode), 0o600)

    def test_scope_and_no_execution(self):
        (self.profile / "AGENTS.md").write_text("private")
        (self.project / "AGENTS.override.md").write_text("local")
        (self.project / ".agents/skills/x").mkdir(parents=True)
        (self.project / ".agents/skills/x/SKILL.md").touch()
        with patch.object(snapshot.profile, "probe_cli", side_effect=AssertionError), \
                patch.object(snapshot.profile, "inspect_project", side_effect=AssertionError):
            a = snapshot.capture(self.profile)
            b = snapshot.capture(self.project, project=True)
        self.assertNotEqual(a["location"], b["location"])
        self.assertEqual(a["candidate"], "AGENTS.md")
        self.assertEqual(b["candidate"], "AGENTS.override.md")
        self.assertEqual(b["files"]["AGENTS.md"], "missing")
        self.assertEqual(b["skills"], {"project": 1})
        self.assertEqual(self.cli(self.output, "--project", self.project).returncode, 0)
        self.assertEqual(json.loads(self.output.read_bytes())["scope"], "project")

    def test_check_version_explicit(self):
        with patch.object(snapshot.profile, "probe_cli", return_value=({"version": "0.1.0"}, None)) as run:
            self.assertEqual(snapshot.capture(self.profile, check_version=True)["version"], "0.1.0")
            run.assert_called_once_with(version_only=True)
        self.assertNotEqual(self.cli(self.output, "--project", self.project, "--check-version").returncode, 0)
        self.assertFalse(self.output.exists())

    def test_only_one_cli_call(self):
        sample = subprocess.CompletedProcess(args=[], returncode=0, stdout=b"codex-cli 0.1.2")
        with patch.object(snapshot.profile.shutil, "which", return_value=str(self.home/"codex")), \
                patch.object(snapshot.profile.subprocess, "run", return_value=sample) as invoked:
            self.assertEqual(snapshot.profile.probe_cli(version_only=True)[0]["version"], "0.1.2")
            invoked.assert_called_once()
            self.assertEqual(invoked.call_args[0][0][-1], "--version")

    def test_existing_files_and_target_folders_untouched(self):
        self.output.write_text("keep")
        for path, opts in ((self.output, []), (self.home/"result.json", []),
                           (self.profile/"new.local.json", []),
                           (self.project/"new.local.json", ["--project", self.project]),
                           (self.profile/"new.local.json", ["--project", self.project])):
            run = self.cli(path, *opts)
            self.assertNotEqual(run.returncode, 0)
            self.assertNotIn(str(self.home).encode(), run.stderr)
        self.assertEqual(self.output.read_text(), "keep")
        self.assertFalse(list(self.home.glob("*/new.local.json")))

    def test_unknown_not_empty(self):
        (self.profile / "AGENTS.override.md").write_bytes(b"x" * (snapshot.profile.MAX_INPUT+1))
        (self.profile / "AGENTS.md").write_text("fine")
        (self.profile / "config.toml").write_text("malformed")
        data = snapshot.capture(self.profile)
        self.assertEqual(data["candidate"], "unknown")
        self.assertEqual(data["files"]["AGENTS.override.md"], "too_large")
        self.assertIsNone(data["mcp"])
        with patch.object(snapshot.profile, "tomllib", None):
            self.assertIsNone(snapshot.registrations(""))

    @unittest.skipIf(snapshot.profile.tomllib is None, "No TOML parser")
    def test_exact_enabled_duplicates_only(self):
        text = """
[mcp_servers.private]
command = "private"
args = ["a"]
[mcp_servers.other]
command = "private"
args = ["b"]
[mcp_servers.disabled]
command = "private"
args = ["a"]
enabled = false
[mcp_servers.same]
args = ["a"]
enabled = true
command = "private"
[mcp_servers.more]
command = "private"
args = ["a"]
env = { KEY = "private-token" }
"""
        self.assertEqual(snapshot.registrations(text), {"enabled": 4, "disabled": 1, "duplicates": [[1, 4]]})
        for bad in ('mcp_servers=3', '[mcp_servers.x]\ncommand="x"\nenabled=4',
                    '[mcp_servers.x]\ncommand="a"\nurl="b"', '[mcp_servers.x]'):
            self.assertIsNone(snapshot.registrations(bad))
        (self.project / ".codex").mkdir()
        (self.project / ".codex/config.toml").write_text(text)
        self.assertEqual(snapshot.capture(self.project, project=True)["mcp"]["duplicates"], [[1, 4]])
        self.assertIsNone(snapshot.capture(self.profile)["mcp"])

    @unittest.skipUnless(shutil.which("node"), "Requires Node.js for the offline consumer")
    def test_python_snapshots_round_trip_through_browser_engine(self):
        examples = ROOT / "docs/examples/rollback"
        target = self.project / "AGENTS.md"
        paths = []
        for label in ("before", "after", "later"):
            if label == "later":
                target.write_bytes(target.read_bytes() + b"\nKeep this later edit.\n")
            else:
                target.write_bytes((examples / label / "rules.md").read_bytes())
            expected = target.read_bytes()
            paths.append(self.home / (label + ".local.json"))
            self.assertEqual(self.cli(paths[-1], "--project", self.project).returncode, 0)
            self.assertEqual(target.read_bytes(), expected)
        code = """
        const fit = require('./scripts/maintenance.cjs'), fs = require('node:fs');
        const [a,b,c] = process.argv.slice(1).map(p=>fit.readSnapshot(fs.readFileSync(p,'utf8')));
        const record = fit.readRecord(fs.readFileSync('docs/examples/rollback/SHA256SUMS','utf8'));
        const proof = s=>fit.compare(a,s,record).files.find(f=>f.name==='AGENTS.md').proof;
        console.log(JSON.stringify([proof(b),proof(c)]));
        """
        run = subprocess.run(["node", "-e", code, *paths], cwd=ROOT, capture_output=True,
                             timeout=10, check=True)
        self.assertEqual(json.loads(run.stdout), ["match", "drift"])
        self.assertEqual(target.read_bytes(), expected)

    def test_refuse_links(self):
        src = self.home / "source"
        src.write_text("keep")
        try:
            self.output.symlink_to(src)
            (self.profile / "AGENTS.md").symlink_to(src)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(snapshot.capture(self.profile)["files"]["AGENTS.md"], "skipped")
        self.assertNotEqual(self.cli(self.output).returncode, 0)
        self.assertEqual(src.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
