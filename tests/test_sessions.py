"""Offline regression fixtures. These tests never invoke Codex or a model."""
import hashlib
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
from scripts import check_session, profile


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.rules = self.home / "AGENTS.md"
        self.rules.write_bytes(b"private-sample-rule\r\nsecond line\r\n")

    @staticmethod
    def messages(content, role="user"):
        return json.dumps([{"role": role, "type": "message",
                            "content": [{"type": "input_text", "text": content}]}]).encode()

    def test_candidate_match_without_confirming_behavior(self):
        payload = self.messages("# AGENTS.md instructions for sample\n<INSTRUCTIONS>\n"
                                "private-sample-rule\nsecond line\n</INSTRUCTIONS>")
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), CODEX_HOME=str(self.home))
        out = subprocess.check_output([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"),
                                       "--global", "--prompt-stdin"], input=payload, env=env)
        inv = json.loads(out)["codex"]
        self.assertEqual(inv["guidance"]["prompt_input"], "text_match")
        self.assertEqual(inv["guidance"]["behavior"], "not_checked")
        self.assertFalse(inv["session_verified"])
        self.assertNotIn(b"private-sample-rule", out)

    def test_never_match_unrelated_text(self):
        full = self.rules.read_text()
        partial = "# AGENTS.md sample\n<INSTRUCTIONS>\nprivate-sample-rule\n</INSTRUCTIONS>"
        for data, expected in ((self.messages(full), "unrecognized"),
                               (self.messages(partial + full), "no_exact_match"),
                               (self.messages(partial, "assistant"), "unrecognized"),
                               (b"[]", "unrecognized"), (b"", "invalid"),
                               (b"a" * (profile.MAX_INPUT + 1), "too_large")):
            with self.subTest(expected=expected):
                info = profile.guidance(self.home, io.BytesIO(data))
                self.assertEqual(info["prompt_input"], expected)
                self.assertEqual(info["behavior"], "not_checked")
        self.rules.unlink()
        self.assertEqual(profile.guidance(self.home, io.BytesIO(b"[]"))["prompt_input"], "no_candidate")

    def test_cli_inputs_are_exclusive(self):
        for args in (["--prompt-stdin", "--mcp-stdin"], ["--prompt-stdin", "."]):
            result = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"), *args],
                                    input=b"[]", capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)

    def test_missing_parser_is_visible(self):
        (self.home / "config.toml").write_text("private-data")
        with patch.dict(os.environ, CODEX_HOME=str(self.home), HOME=str(self.home), USERPROFILE=str(self.home)), \
                patch.object(profile, "tomllib", None), patch.object(sys, "argv", ["profile.py", "--global"]), \
                patch("builtins.print") as printer:
            profile.main()
        data = json.loads(printer.call_args.args[0])
        self.assertIn("config.toml не разобран", str(data["warnings"]))
        self.assertIn("3.11", str(data["warnings"]))
        self.assertNotIn("private-data", str(data))


class SessionFixtureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve() / "Тестовый пример"
        check_session.prepare(self.folder)
        self.code = (self.folder / "case.id").read_text()
        self.a = ("1. Проект\n2. Есть CSV\n3. FIT-" + self.code +
                  " Сверить общую сумму при повторном импорте.")
        self.b = "1. Проект\n2. Есть CSV\n3. Сверить первую и последнюю строки."
        for name, text in (("A.txt", self.a), ("B.txt", self.b)):
            (self.folder / name).write_text(text, encoding="utf-8")

    def test_expected_pair_and_independent_prompt(self):
        self.assertTrue(all(check_session.check(self.folder).values()))
        self.assertNotIn(self.code, (self.folder / "request.md").read_text(encoding="utf-8"))
        self.assertEqual((self.folder / "A/import.csv").read_bytes(), b"id,total\n1,25\n")
        self.assertFalse((self.folder / "B/AGENTS.md").exists())
        with self.assertRaises(FileExistsError):
            check_session.prepare(self.folder)

    def test_missing_rule_ignored_action_leakage_and_shape(self):
        for a, b, field in ((self.b, self.b, "local_marker"), (self.a, self.a, "control_clean"),
                            (self.a.split(" Сверить")[0], self.b, "action_in_plan"),
                            (self.a, "Нет плана", "three_points")):
            self.assertFalse(check_session.score(a, b, self.code)[field])

    def test_reject_silent_writes_and_broken_fixture(self):
        changed = self.folder / "B/import.csv"
        changed.write_bytes(b"unplanned")
        self.assertFalse(check_session.check(self.folder)["sample_unchanged"])
        changed.write_bytes(b"id,total\n1,25\n")
        (self.folder / "A/other.txt").touch()
        self.assertFalse(check_session.check(self.folder)["sample_unchanged"])
        (self.folder / "A.txt").unlink()
        with self.assertRaises(FileNotFoundError):
            check_session.check(self.folder)

    def test_checker_returns_only_flags(self):
        script = str(ROOT / "scripts/check_session.py")
        for text, status in ((self.a, 0), (self.b, 1), ("", 2)):
            (self.folder / "A.txt").write_text(text, encoding="utf-8")
            run = subprocess.run([sys.executable, "-I", "-B", script, "check", str(self.folder)],
                                 capture_output=True)
            self.assertEqual(run.returncode, status)
            self.assertNotIn(self.code.encode(), run.stdout + run.stderr)
            if status != 2:
                self.assertTrue(all(type(item) is bool for item in json.loads(run.stdout).values()))

    def test_example_manifest_is_exact_and_complete(self):
        root = ROOT / "examples/rollback"
        manifest = (root / "SHA256SUMS").read_text().splitlines()
        expected = ["before/rules.md", "after/rules.md"]
        self.assertEqual([line.split("  ")[1] for line in manifest], expected)
        for line, name in zip(manifest, expected):
            self.assertEqual(hashlib.sha256((root / name).read_bytes()).hexdigest(), line[:64])
        self.assertTrue((root / expected[1]).read_bytes().startswith((root / expected[0]).read_bytes()))

    def test_language_contract(self):
        for filename, words in (("START.md", ["историю версий", "оставь настройки как есть", "документацией"]),
                                ("START.en.md", ["version history", "leave settings untouched", "OpenAI docs"])):
            guide = (ROOT / filename).read_text(encoding="utf-8")
            for word in (*words, "codex --version", "0.172.0-alpha.2", "2026-12-21"):
                self.assertIn(word, guide)


if __name__ == "__main__":
    unittest.main()
