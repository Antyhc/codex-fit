"""Verify that the public recipe index is reproducible and independent of the profile."""
import os
from pathlib import Path
import re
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

    def test_selection_stays_read_only_and_distinguishes_overlapping_tasks(self):
        for lang, guardrails, report, pr, ci, approval in (
                ("ru", ("только план", "дождись ответа", "дубли", "до трёх", "если всё уже есть"),
                 "строки без покрытия", "текст для PR", "заданий CI", "после разрешения сохранить"),
                ("en", ("plan only", "and wait", "equivalents", "up to three", "if everything is covered"),
                 "missed lines", "PR description", "CI jobs", "after approval to save")):
            with self.subTest(lang=lang):
                header, body = catalog(lang).split("|---|---|---|---|\n")
                table, after = body.split("\n\n", 1)
                self.assertIn("AGENTS.md", header)
                self.assertNotIn("SKILL.md", header)
                for phrase in guardrails:
                    self.assertIn(phrase, header.lower())
                self.assertIn(approval, after.lower())
                rows = {k: line.split("|")[-2] for k, line in zip(MODULE["NAMES"], table.splitlines())}
                for key, exclusion in (("coverage", report), ("diff", pr), ("failed", ci), ("perf", "EXPLAIN")):
                    self.assertIn(exclusion, rows[key])

    def test_selection_examples_match_across_languages(self):
        # Check the manual test cases, not the answers a model would give.
        guide = (ROOT / "docs" / "selection.md").read_text(encoding="utf-8")
        languages = guide.split('<a id="english"></a>')
        self.assertEqual(len(languages), 2)
        examples = []
        for part in languages:
            rows = part.split("|---|---|\n")[1].split("\n\n", 1)[0].splitlines()
            keys = [re.findall(r"`([a-z]+)`", row) for row in rows]
            self.assertTrue(all(key in MODULE["NAMES"] for group in keys for key in group))
            self.assertGreaterEqual(len(keys), 7)
            examples.append(keys)
        self.assertEqual(*examples)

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
