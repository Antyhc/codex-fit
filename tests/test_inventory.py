"""Profile inventory tests use only synthetic, isolated home directories."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import profile


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.root = self.home / "custom profile"
        self.root.mkdir()
        config = patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                            CODEX_HOME=str(self.root))
        config.start()
        self.addCleanup(config.stop)

    def test_default_and_empty_profile(self):
        del os.environ["CODEX_HOME"]
        inventory = profile.codex_inventory(self.home)
        self.assertEqual(inventory["location"], "default")
        self.assertIsNone(inventory["guidance"]["candidate"])
        self.assertEqual(inventory["config"]["status"], "missing")
        self.assertEqual(inventory["cli_mcp"]["status"], "not_requested")
        self.assertFalse(inventory["session_verified"])

    def test_guidance_nonempty_and_unknown_precedence(self):
        main = self.root / "AGENTS.md"
        override = self.root / "AGENTS.override.md"
        main.write_text("private-rule")
        for raw, state, expected in ((b" \n", "empty", main.name),
                                     (b"other-rule", "present", override.name),
                                     (b"\xff", "unavailable", "unknown"),
                                     (b"x" * (profile.MAX_INPUT+1), "too_large", "unknown")):
            with self.subTest(state=state):
                override.write_bytes(raw)
                info = profile.guidance(self.root)
                self.assertEqual(info["files"][override.name], state)
                self.assertEqual(info["candidate"], expected)
                self.assertNotIn("-rule", str(info))

    @unittest.skipIf(profile.tomllib is None, "No TOML parser in this environment")
    def test_local_and_cli_are_separate_and_anonymous(self):
        (self.root / "config.toml").write_text("""
[mcp_servers.private_name]
command = "private_command"
env = { EXAMPLE = "private_value" }
[mcp_servers.other]
enabled = false
command = "other"
[[skills.config]]
path = "private_path"
enabled = false
""")
        (self.root / "AGENTS.md").write_text("private-rule")
        sample = [{"name": "private_name", "enabled": False, "transport": {"url": "private_url"}}]
        out = subprocess.check_output(
            [sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"), "--global", "--mcp-stdin"],
            input=json.dumps(sample).encode(), cwd=self.home)
        data = json.loads(out)
        self.assertFalse(data["project_scanned"])
        info = data["codex"]
        self.assertEqual(info["config"]["mcp"], {"status": "ok", "enabled": 1, "disabled": 1})
        self.assertEqual(info["config"]["disabled_skill_entries"], 1)
        self.assertEqual(info["cli_mcp"], {"status": "ok", "enabled": 0, "disabled": 1})
        self.assertEqual(info["guidance"]["candidate"], "AGENTS.md")
        self.assertFalse(info["session_verified"])
        for word in ("private", self.home.name, self.root.name):
            self.assertNotIn(word.encode(), out)

    @unittest.skipIf(profile.tomllib is None, "No TOML parser in this environment")
    def test_single_registration_comparison(self):
        (self.root / "config.toml").write_text('[mcp_servers.private_name]\ncommand="test"')
        for name, expected in (("private_name", "enabled"), ("private", "not_listed")):
            result = subprocess.check_output(
                [sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"),
                 "--global", "--mcp-stdin", "--check-mcp", name],
                input=b'[{"name":"private_name","enabled":false}]', cwd=self.home)
            self.assertNotIn(b"private", result)
            info = json.loads(result)["codex"]
            self.assertEqual(info["config"]["mcp"]["requested_server"], expected)
            self.assertEqual(info["cli_mcp"]["requested_server"],
                             "disabled" if expected == "enabled" else "not_listed")

    def test_unavailable_parser(self):
        (self.root / "config.toml").write_text("no parser")
        with patch.object(profile, "tomllib", None), patch.object(Path, "open", side_effect=AssertionError):
            data = profile.config_summary(self.root / "config.toml")
        self.assertEqual(data["status"], "requires_python_3_11")

    @unittest.skipIf(profile.tomllib is None, "No TOML parser in this environment")
    def test_malformed_toml_never_echoed(self):
        path = self.root / "config.toml"
        for text in ("[private", 'mcp_servers="private"', 'skills.config="private"'):
            path.write_text(text)
            self.assertEqual(profile.config_summary(path), {"status": "invalid"})
        path.write_text('[mcp_servers.test]\nenabled = "false"')
        self.assertEqual(profile.config_summary(path)["mcp"], {"status": "invalid"})

    def test_cli_no_guessing(self):
        for raw in (b"", b"not-json-private", b"{}", b"\xff", b'[{"name":"private"}]',
                    b'[{"name":"private","enabled":"true"}]', b"[null]"):
            self.assertEqual(profile.cli_summary(io.BytesIO(raw)), {"status": "invalid"})
        self.assertEqual(profile.cli_summary(io.BytesIO(b"[]" + b" " * profile.MAX_INPUT)),
                         {"status": "too_large"})
        self.assertEqual(profile.cli_summary(io.BytesIO(b"[]")), {"status": "ok", "enabled": 0, "disabled": 0})

    def test_skill_markers_no_content_reads(self):
        user = self.home / ".agents/skills"
        for folder in (user / "private", self.root / "skills/.system/tool"):
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text("private")
        (user / "ignored.txt").touch()
        with patch.object(Path, "open", side_effect=AssertionError):
            info = profile.codex_inventory(self.home)["skill_files"]
        for origin in ("user", "profile"):
            self.assertEqual(info[origin], {"status": "ok", "files": 1})
        self.assertEqual(profile.skill_files(user, cap=1)["status"], "partial")
        (user / "a/b/c/d").mkdir(parents=True)
        self.assertEqual(profile.skill_files(user)["status"], "partial")
        self.assertNotIn("private", str(info))

    def test_skip_links_and_indirect_links(self):
        link = self.root / "AGENTS.override.md"
        (self.root / "AGENTS.md").write_text("test")
        try:
            link.symlink_to(self.root / "AGENTS.md")
            (self.home / ".agents").symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are unavailable")
        (self.root / "skills").mkdir()
        info = profile.codex_inventory(self.home)
        self.assertEqual(info["guidance"]["candidate"], "unknown")
        self.assertEqual(info["skill_files"]["user"], {"status": "skipped"})

    def test_relative_home_does_not_read_project(self):
        os.environ["CODEX_HOME"] = "relative"
        info = profile.codex_inventory(self.home)
        self.assertEqual(info["config"]["status"], "skipped")
        self.assertEqual(info["guidance"]["candidate"], "unknown")

    def test_windows_and_wsl_warnings(self):
        for system, release, expected in (("Windows", "11", False), ("Linux", "5.15-microsoft", True),
                                           ("Linux", "6.8", False)):
            with self.subTest(system=system, release=release), \
                    patch.dict(os.environ, WSL_INTEROP="", WSL_DISTRO_NAME=""), \
                    patch.object(profile.platform, "system", return_value=system), \
                    patch.object(profile.platform, "release", return_value=release), \
                    patch.object(sys, "argv", ["profile.py", "--global"]), \
                    patch("builtins.print") as printer:
                profile.main()
                result = json.loads(printer.call_args.args[0])
                self.assertEqual(result["wsl"], expected)
                self.assertEqual("Windows и WSL" in str(result["warnings"]), system == "Windows" or expected)
                if expected or system == "Windows":
                    self.assertIn("отдельно в Windows и в WSL", str(result["warnings"]))

    def test_project_keeps_profile_separate(self):
        project = self.home / "project"
        project.mkdir()
        with patch.object(profile, "codex_inventory", side_effect=AssertionError), \
                patch.object(sys, "argv", ["profile.py", str(project)]), patch("builtins.print"):
            profile.main()
        run = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"),
                              str(project), "--mcp-stdin"], input=b"[]", capture_output=True)
        self.assertEqual(run.returncode, 2)
        self.assertFalse(run.stdout)


if __name__ == "__main__":
    unittest.main()
