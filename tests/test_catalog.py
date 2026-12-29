"""Verify that the public recipe index is reproducible and independent of the profile."""
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "recipes.py"
MODULE = runpy.run_path(str(SCRIPT))
catalog = MODULE["catalog"]


class CatalogTests(unittest.TestCase):
    def run_cli(self, *args, code=0):
        with tempfile.TemporaryDirectory() as tmp:
            home = str(Path(tmp).resolve())
            result = subprocess.run(
                [sys.executable, "-I", "-B", SCRIPT, *args],
                cwd=home, env=dict(os.environ, HOME=home, USERPROFILE=home),
                capture_output=True, timeout=15)
            self.assertEqual(result.returncode, code, result.stderr)
            self.assertEqual(list(Path(home).iterdir()), [])
            return result.stdout

    def test_catalog_matches_local_sources_in_each_language(self):
        for lang, suffix, marker in (("ru", ".md", "Когда"), ("en", ".en.md", "When")):
            with self.subTest(lang=lang):
                with patch.object(Path, "home", side_effect=AssertionError("Profile access")):
                    text = catalog(lang)
                self.assertEqual(self.run_cli("catalog", "--lang", lang), text.encode("utf-8"))
                self.assertTrue(text.endswith("\n"))
                self.assertIn(f"](../docs/recipes{suffix})", text)
                self.assertIn("~/.agents/skills/<name>/SKILL.md", text)
                rows = [line for line in text.splitlines() if line.startswith("| [")]
                self.assertEqual(len(rows), len(MODULE["NAMES"]))
                for key, row in zip(MODULE["NAMES"], rows):
                    filename = key + suffix
                    body = (ROOT / "recipes" / filename).read_text(encoding="utf-8")
                    name, _ = MODULE["metadata"](key, body)
                    when = body.split(f"**{marker}** — ")[1].splitlines()[0].removesuffix(".")
                    skip_marker = "Пропустить" if lang == "ru" else "Skip"
                    skip = body.split(f"**{skip_marker}** — ")[1].splitlines()[0].removesuffix(".")
                    self.assertTrue(skip.strip(), "Missing skip criterion")
                    self.assertEqual(row, f"| [{key}]({filename}) | `{name}` | {when} | {skip} |")

    def test_catalog_rejects_bad_sources(self):
        data = (ROOT / "recipes" / "logs.md").read_bytes()
        for bad in (data.replace(b"analyze-logs", b"unexpected"), data.replace("Когда".encode(), b"When"),
                    data + "\n**Когда** — ещё один вариант\n".encode(),
                    data.replace("Пропустить".encode(), b"Skip"),
                    data + "\n**Пропустить** — дубль\n".encode(),
                    data.replace("**Пропустить** — ".encode(), "**Пропустить** — |".encode())):
            def read(path):
                return bad if path.name == "logs.md" else path.read_bytes()

            with patch.dict(catalog.__globals__, read=read), self.assertRaises(ValueError):
                catalog("ru")
        with self.assertRaises(ValueError):
            catalog("unknown")

    def test_catalog_never_accepts_a_target_or_skill_selection(self):
        for extra in (("--global",), ("--project", "."), ("logs",)):
            self.run_cli("catalog", "--lang", "ru", *extra, code=2)
        for action in ("plan", "enable", "undo"):
            self.run_cli(action, "--lang", "en", "logs", code=2)
