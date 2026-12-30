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
SCRIPT = ROOT / "tools" / "recipes.py"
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
                    filename = (f"{key}.md" if lang == "ru" else
                                f"../skills/codex-fit-{MODULE['NAMES'][key]}/SKILL.md")
                    body = (ROOT / "recipes" / filename).read_text(encoding="utf-8")
                    name, _ = MODULE["metadata"](key, body)
                    when = body.split(f"**{marker}** — ")[1].splitlines()[0].removesuffix(".")
                    skip_marker = "Пропустить" if lang == "ru" else "Skip"
                    skip = body.split(f"**{skip_marker}** — ")[1].splitlines()[0].removesuffix(".")
                    self.assertTrue(skip.strip(), "Missing skip criterion")
                    self.assertEqual(row, f"| [{key}]({filename}) | `{name}` | {when} | {skip} |")

    def test_selection_stays_read_only_and_distinguishes_overlapping_tasks(self):
        for lang, guardrails, report, pr, ci, approval in (
                ("ru", ("только план", "дождись ответа", "дубли", "всех 33", "если всё уже есть"),
                 "строки без покрытия", "текст для PR", "заданий CI", "после разрешения сохранить"),
                ("en", ("plan only", "and wait", "equivalents", "all 33", "if everything is covered"),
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

    def test_approval_is_for_the_recommended_set_or_subset_and_tools_are_separate(self):
        for lang, phrases, old_cap in (
                ("ru", ("одним ответом", "часть по номерам", "явного согласия", "установку отдельно"), "до трёх"),
                ("en", ("one reply", "subset by number", "explicit approval", "separate approval"), "up to three")):
            for profile in (None, "game-development"):
                with self.subTest(lang=lang, profile=profile):
                    text = catalog(lang, profile).lower()
                    header, body = text.split("|---|---|---|---|\n")
                    for phrase in phrases:
                        self.assertIn(phrase, header)
                    self.assertNotIn(old_cap, text)
                    self.assertIn("~/.agents/skills/<name>/skill.md", body)
                    self.assertIn("sha-256", body)

    def test_recommendations_identify_optional_helpers_without_running_them(self):
        for lang, suffix in (("ru", ""), ("en", ".en")):
            intro = catalog(lang).split("|---|", 1)[0]
            self.assertIn(f"](../docs/recipes{suffix}.md#helpers)", intro)
            self.assertIn("Не скачивай и не запускай" if lang == "ru" else "Never download or run", intro)
            for key in MODULE["HELPER_ARGS"]:
                self.assertIn(f"`{key}.py`", intro)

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

    def test_game_profile_is_a_bilingual_read_only_shortlist(self):
        for lang, suffix, guide in (("ru", ".ru", ""), ("en", "", ".en")):
            with self.subTest(lang=lang):
                page = ROOT / f"recipes/profiles/game-development{suffix}.md"
                with patch.object(Path, "home", side_effect=AssertionError("Profile access")):
                    text = catalog(lang, "game-development")
                self.assertEqual(text.encode("utf-8"), page.read_bytes())
                self.assertEqual(self.run_cli("catalog", "--lang", lang, "--profile", "game-development"),
                                 page.read_bytes())
                ids = re.findall(r"^\| \[([a-z]+)\]", text, re.M)
                self.assertEqual(ids, ["task", "tune", "replay", "audit"])
                for key in ids:
                    name = "codex-fit-" + MODULE["NAMES"][key]
                    target = f"../{key}.md" if lang == "ru" else f"../../skills/{name}/SKILL.md"
                    self.assertIn(f"[{key}]({target}) | `{name}`", text)
                for target in re.findall(r"\]\(([^)]+)\)", text):
                    self.assertTrue((page.parent / target.split("#")[0]).is_file(), target)
                self.assertIn(f"](recipes/profiles/{page.name})",
                              (ROOT / f"README{suffix}.md").read_text(encoding="utf-8"))
                self.assertIn(f"catalog --lang {lang} --profile game-development",
                              (ROOT / f"docs/recipes{guide}.md").read_text(encoding="utf-8"))
                self.assertIn(f"](profiles/{page.name})", catalog(lang))
                for phrase in (("только план", "дубли", "всех четырёх", "явного согласия") if lang == "ru"
                               else ("plan only", "equivalents", "all four", "explicit approval")):
                    self.assertIn(phrase, text.lower())

    def test_game_profile_reads_only_its_four_sources(self):
        seen = []

        def observe(path):
            seen.append(path.name)
            return path.read_bytes()

        with patch.dict(catalog.__globals__, read=observe):
            self.assertIn("Game Development", catalog("ru", "game-development"))
        self.assertEqual(seen, ["task.md", "tune.md", "replay.md", "audit.md"])
        with self.assertRaises(ValueError):
            catalog("en", "../task")
        self.run_cli("catalog", "--lang", "en", "--profile", "other", code=2)

    def test_game_profile_never_targets_or_changes_skills(self):
        options = ("--lang", "ru", "--profile", "game-development")
        for extra in (("--global",), ("--project", "."), ("replay",), ("--with-tools",)):
            self.run_cli("catalog", *options, *extra, code=2)
        for action in ("plan", "enable", "undo", "updates"):
            ids = () if action == "updates" else ("audit",)
            self.run_cli(action, *options, "--global", *ids, code=2)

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
