"""Run plan, enable and undo only in synthetic homes and project folders."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "recipes.py"
LOGS = Path(".agents/skills/codex-fit-analyze-logs")
FORM = Path(".agents/skills/codex-fit-test-form")


class RecipeCommands(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "Профиль A"
        self.project = self.root / "Проект B"
        self.home.mkdir()
        self.project.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))

    def call(self, operation, *keys, lang="ru", project=False, code=0):
        scope = ["--project", str(self.project)] if project else ["--global"]
        result = subprocess.run([sys.executable, "-I", "-B", SCRIPT, operation, "--lang", lang, *scope, *keys],
                                cwd=self.root, env=self.env, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn(str(self.root).encode(), result.stdout + result.stderr)

    def test_scopes_and_idempotence(self):
        self.call("plan", "logs", "search", "form")
        self.assertEqual(list(self.home.iterdir()), [])
        self.call("enable", "logs", "search", "form")
        self.call("enable", "logs", lang="en", project=True)
        for root, name in [(self.home, "logs.md"), (self.project, "logs.en.md")]:
            self.assertEqual((root / LOGS / "SKILL.md").read_bytes(), (ROOT / "recipes" / name).read_bytes())
        stamp = self.home / LOGS / ".codex-fit.json"
        before = stamp.stat().st_mtime_ns
        self.call("enable", "logs")
        self.assertEqual(stamp.stat().st_mtime_ns, before)
        self.call("undo", "logs")
        self.call("undo", "logs")
        self.assertFalse((self.home / LOGS).exists())
        self.assertTrue((self.home / FORM).is_dir())
        self.assertTrue((self.project / LOGS).is_dir())
        self.call("undo", "logs", lang="en", project=True)
        self.assertFalse((self.project / LOGS).exists())

    def test_conflict_prevents_partial_enable_or_undo(self):
        self.call("enable", "logs", "form")
        modified = self.home / FORM / "SKILL.md"
        modified.write_bytes(b"edited")
        self.call("undo", "logs", "form", code=1)
        self.call("enable", "calls", "form", code=1)
        self.assertTrue((self.home / LOGS / "SKILL.md").exists())
        self.assertEqual(modified.read_bytes(), b"edited")
        self.assertEqual(len(list((self.home / ".agents/skills").iterdir())), 2)

    def test_never_adopt_unmanaged_files_or_moved_receipts(self):
        self.call("enable", "logs")
        shutil.copytree(self.home / LOGS, self.project / LOGS)
        self.call("undo", "logs", project=True, code=1)
        note = self.project / LOGS / ".codex-fit.json"
        note.unlink()
        self.call("enable", "logs", project=True)
        self.call("undo", "logs", project=True)
        self.assertFalse(note.exists())
        self.assertTrue((self.project / LOGS / "SKILL.md").exists())

    def test_reject_invalid_selection(self):
        for keys in ((), ("logs", "logs"), ("custom",), ("search", "logs", "calls", "form")):
            self.call("enable", *keys, code=2)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_no_traversal_through_links(self):
        try:
            (self.home / ".agents").symlink_to(self.project, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks not available on this runner")
        self.call("enable", "logs", code=1)
        self.assertEqual(list(self.project.iterdir()), [])
