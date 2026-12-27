"""Regression cases for choosing one check. Synthetic inputs only."""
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


class AdviceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.project = self.home / "Папка private-project"
        self.project.mkdir()
        self.manifest = self.project / "package.json"
        self.config = self.home / ".codex"
        self.config.mkdir()
        config = patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                            CODEX_HOME=str(self.config))
        config.start()
        self.addCleanup(config.stop)

    def cli(self, *args, data=b"", expect=0):
        proc = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"), *args],
                              cwd=self.home, input=data, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, expect, proc.stderr)
        if expect:
            self.assertFalse(proc.stdout)
            return
        self.assertNotIn(b"private-", proc.stdout + proc.stderr)
        self.assertNotIn(str(self.home).encode(), proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        advice = result["next_check"]
        self.assertEqual(set(advice), {"source", "why", "id", "check"})
        source = result
        for key in advice["source"].split("."):
            source = source[key]
        return result

    def test_metadata_only_even_if_manifest_exists(self):
        self.manifest.write_bytes(b'{"dependencies":{"express":"1"}}')
        (self.project / "server.ts").touch()
        (self.project / "AGENTS.md").write_bytes(b"private-rules")
        with patch.object(Path, "open", side_effect=AssertionError), patch("builtins.open", side_effect=AssertionError):
            info = profile.inspect_project(self.project)
        self.assertEqual(info["web_context"]["package_json"], {"status": "not_requested"})
        self.assertEqual(info["web_context"]["kind"], "unknown")
        self.assertEqual(profile.project_check(info)["id"], "clarify")
        self.assertNotIn("браузер", str(self.cli(self.project)))

    def test_same_extension_distinct_advice_and_no_script_execution(self):
        (self.project / "index.ts").touch()
        for deps, expected, advice in [
            ({"express": "1"}, "server", "api"),
            ({"react": "1", "@playwright/test": "1"}, "ui", "ui"),
            ({"fastify": "1", "react-dom": "1"}, "mixed", "choose_layer"),
            ({"typescript": "1", "playwright": "1"}, "unknown", "clarify"),
            ({"react": "1", "react-native": "1"}, "unknown", "clarify"),
        ]:
            with self.subTest(deps=deps):
                self.manifest.write_text(json.dumps({
                    "name": "private-package", "dependencies": {**deps, "private-key": "private-value"},
                    "scripts": {"test": "private-command", "private-name": "private-arg", "lint": " "}}))
                with patch.object(profile.subprocess, "run", side_effect=AssertionError), \
                        patch.object(os, "system", side_effect=AssertionError):
                    info = profile.inspect_project(self.project, package_json=True)
                result = self.cli("--package-json", self.project)
                self.assertNotIn("codex", result)
                context = result["web_context"]
                self.assertEqual(context, info["web_context"])
                self.assertEqual(context["kind"], expected)
                self.assertEqual(context["package_json"]["scripts_declared"], ["test"])
                self.assertEqual(result["next_check"]["id"], advice)
                self.assertEqual("браузере" in result["next_check"]["check"], advice == "ui")
                self.assertEqual(bool(context["evidence"]), expected != "unknown")

    def test_regular_names_and_excluded_directories(self):
        for sub in ("node_modules", ".git", "build"):
            (self.project / sub).mkdir()
            (self.project / sub / "form.vue").touch()
        (self.project / "openapi.yaml").touch()
        self.assertEqual(self.cli(self.project)["next_check"]["id"], "api")
        (self.project / "form.svelte").touch()
        self.assertEqual(self.cli(self.project)["next_check"]["id"], "choose_layer")
        (self.project / "openapi.yaml").unlink()
        self.assertEqual(self.cli(self.project)["next_check"]["id"], "ui")

    def test_no_project_content_beyond_root_manifest(self):
        sub = self.project / "src"
        sub.mkdir()
        (sub / "package.json").write_text('{"dependencies":{"vue":"3"}}')
        self.manifest.write_text('{"devDependencies":{"fastify":"1"}}', encoding="utf-8-sig")
        (self.project / ".env").touch()
        for rule in profile.RULES:
            (self.project / rule).write_bytes(b"private-rule")
        with patch.object(profile, "read_local", wraps=profile.read_local) as read:
            profile.inspect_project(self.project, package_json=True)
            read.assert_called_once_with(self.manifest)
        result = self.cli("--package-json", self.project)
        self.assertEqual(result["next_check"]["id"], "api")
        self.assertEqual(result["root_rule_files"], {rule: "present" for rule in profile.RULES})
        self.assertIn("может перекрыть", str(result["warnings"]))
        self.assertNotIn("candidate", str(result))

    def test_bad_manifest_states_are_visible(self):
        for content, status in [(None, "missing"), (b"[private-data", "invalid"),
                                (b'{"value":NaN}', "invalid"),
                                (b'{"dependencies":[]}', "invalid"), (b'{"scripts":{"test":42}}', "invalid"),
                                (b'{"scripts":{},"scripts":{}}', "invalid"), (b"\xff", "unavailable"),
                                (b"x" * (profile.MAX_INPUT + 1), "too_large"),
                                (b"[" * 2000, "invalid")]:
            if content:
                self.manifest.write_bytes(content)
            row = self.cli("--package-json", self.project)
            self.assertEqual(row["web_context"]["package_json"], {"status": status})
            self.assertIn("package.json", str(row["warnings"]))
            self.assertEqual(row["web_context"]["kind"], "unknown")

    def test_linked_inputs_are_skipped(self):
        outside = self.home / "other.json"
        outside.write_bytes(b'{"dependencies":{"express":"1"}}')
        link = self.home / "alias"
        (self.project / "nested").mkdir()
        try:
            self.manifest.symlink_to(outside)
            link.symlink_to(self.project, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are unavailable")
        result = self.cli("--package-json", self.project)
        self.assertEqual(result["web_context"]["package_json"], {"status": "skipped"})
        self.cli("--package-json", link / "nested", expect=2)

    def test_manifest_opt_in_needs_explicit_project(self):
        for args in (["--package-json"], ["--global", "--package-json"],
                     ["--package-json", "--probe-cli", self.project], ["--pack", self.project]):
            self.cli(*args, expect=2)
        result = self.cli("--global")
        self.assertNotIn("root_rule_files", result)
        self.assertNotIn("web_context", result)
        self.assertEqual(result["next_check"]["id"], "verify")

    def test_non_web_examples(self):
        for file, expected in [("events.jsonl", "records"), ("lib.cs", "references"),
                               ("fix.py", "small_test"), ("README.md", "ask")]:
            path = self.project / file
            path.touch()
            self.assertEqual(self.cli(self.project)["next_check"]["id"], expected)
            path.unlink()
        (self.project / "app.csproj").touch()
        self.manifest.write_bytes(b"{}")
        self.assertEqual(self.cli(self.project)["next_check"]["id"], "references")

    @unittest.skipIf(profile.tomllib is None, "Needs a TOML parser")
    def test_mcp_comparison_without_disclosing_names(self):
        config = self.config / "config.toml"
        config.write_text('[mcp_servers.private-one]\ncommand="private-arg"')
        for data, target, expected in [
            (b"[]", False, "counts_differ"),
            (b'[{"name":"private-two","enabled":true}]', False, "same_counts"),
            (b'[{"name":"private-two","enabled":true}]', True, "server_differs"),
            (b"broken", False, "inconclusive")
        ]:
            args = ["--check-mcp", "private-one"] if target else []
            row = self.cli("--global", "--mcp-stdin", *args, data=data)
            self.assertEqual(row["codex"]["mcp_comparison"], expected)
            self.assertEqual(row["next_check"]["id"] == "mcp", expected in {"counts_differ", "server_differs"})
            self.assertFalse(row["codex"]["session_verified"])
        config.unlink()
        row = self.cli("--global", "--mcp-stdin", data=b"[]")
        self.assertEqual(row["codex"]["mcp_comparison"], "inconclusive")

    def test_overlapping_rules_are_visible_only_in_the_right_scope(self):
        for rule in profile.RULES:
            (self.config / rule).write_bytes(b"private-text")
        self.assertEqual(self.cli("--global")["next_check"]["id"], "override")
        self.assertEqual(self.cli(self.project)["next_check"]["id"], "ask")
        (self.config / profile.RULES[0]).write_bytes(b"   ")
        self.assertEqual(self.cli("--global")["next_check"]["id"], "verify")


if __name__ == "__main__":
    unittest.main()
