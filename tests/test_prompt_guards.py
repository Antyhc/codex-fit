"""Verify the standalone report and reject unsafe edits to either source guide."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import sync_prompts


class PromptGuards(unittest.TestCase):
    def test_only_report_mode_and_steps_one_to_three(self):
        for suffix, checklist in (("", "цель · область · режим · где остановишься"),
                                  (".en", "goal · scope · mode · where you will stop")):
            guide = (ROOT / f"START{suffix}.md").read_text(encoding="utf-8")
            report = (ROOT / f"REPORT{suffix}.md").read_text(encoding="utf-8")
            self.assertIn(checklist, report.splitlines()[2])
            self.assertEqual(re.findall(r"^## (\d+)\.", report, re.M), ["1", "2", "3"])
            intro, steps = report.split("\n## 1.", 1)
            self.assertEqual(intro.count("- **"), 1)
            self.assertLessEqual(len(report), 600)
            self.assertEqual(report, sync_prompts.report_only(guide, f"START{suffix}.md"))
            self.assertIn("не выполняй" if not suffix else "without running", intro)
            self.assertIn("Остановись" if not suffix else "Stop there", steps)
            for marker in ("install/update", "changes.md", "SHA256SUMS", "git stash"):
                self.assertNotIn(marker, report)

    def test_ambiguous_or_misplaced_sections_fail_closed(self):
        for file in ("START.md", "START.en.md"):
            guide = (ROOT / file).read_text(encoding="utf-8")
            for old, new in (("## 2.", "## 2. Duplicate\n\n## 2."),
                             ("## 3.", "## 4."), ("## 4.", ""), ("## 4.", " ## 4."),
                             ("## 4.", "SHA256SUMS\n\n## 4."), ("- **", "Other ")):
                with self.subTest(file=file, replacement=new), self.assertRaises(ValueError):
                    sync_prompts.report_only(guide.replace(old, new, 1), file)

    def test_check_reports_drift_without_rewriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            shutil.copytree(ROOT / "recipes", root / "recipes")
            for path in ("START.md", "START.en.md", "Codex-Fit.html", "scripts/sync_prompts.py",
                         "scripts/usage.cjs", "scripts/maintenance.cjs"):
                shutil.copyfile(ROOT / path, root / path)
            command = [sys.executable, "-I", "-B", "scripts/sync_prompts.py"]
            subprocess.run(command, cwd=root, capture_output=True, check=True)
            stale = root / "REPORT.md"
            stale.write_bytes(b"edited")
            (root / "REPORT.en.md").unlink()
            result = subprocess.run([*command, "--check"], cwd=root, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"REPORT.md", result.stderr)
            self.assertIn(b"REPORT.en.md", result.stderr)
            self.assertEqual(stale.read_bytes(), b"edited")
            self.assertFalse((root / "REPORT.en.md").exists())

    def test_recipe_integrity(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "recipes", root / "recipes")
            sample = root / "recipes" / "form.en.md"
            good = sample.read_text(encoding="utf-8")
            with patch.object(sync_prompts, "ROOT", root):
                self.assertEqual(len(sync_prompts.read_recipes()), 5)
                for bad in (good.replace("test-form", "new-name"), good.replace("**Check**", ""),
                            good + "extra\\n" * 25, good + "```\\n"):
                    sample.write_text(bad, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        sync_prompts.read_recipes()
                sample.unlink()
                with self.assertRaises(FileNotFoundError):
                    sync_prompts.read_recipes()
