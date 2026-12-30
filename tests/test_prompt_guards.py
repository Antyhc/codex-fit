"""Verify the standalone report and reject unsafe edits to either source guide."""
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import sync_prompts


class PromptGuards(unittest.TestCase):
    def test_only_report_mode_and_steps_one_to_three(self):
        for suffix, checklist in (("", "цель · область · режим · где остановишься"),
                                  (".en", "goal · scope · mode · where you will stop")):
            guide = (ROOT / "docs" / f"START{suffix}.md").read_text(encoding="utf-8")
            report = (ROOT / "docs" / f"REPORT{suffix}.md").read_text(encoding="utf-8")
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
            guide = (ROOT / "docs" / file).read_text(encoding="utf-8")
            for old, new in (("## 2.", "## 2. Duplicate\n\n## 2."),
                             ("## 3.", "## 4."), ("## 4.", ""), ("## 4.", " ## 4."),
                             ("## 4.", "SHA256SUMS\n\n## 4."), ("- **", "Other ")):
                with self.subTest(file=file, replacement=new), self.assertRaises(ValueError):
                    sync_prompts.report_only(guide.replace(old, new, 1), file)

    def test_check_reports_drift_without_rewriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "tools").mkdir()
            (root / "docs/examples/ab").mkdir(parents=True)
            shutil.copytree(ROOT / "recipes", root / "recipes")
            shutil.copytree(ROOT / "skills", root / "skills")
            for path in ("README.md", "README.ru.md", "docs/START.md", "docs/START.en.md", "Codex-Fit.html", "tools/sync_prompts.py",
                         "tools/usage.cjs", "tools/maintenance.cjs", "tools/recipes.py", "tools/ab_report.py",
                         "docs/examples/ab/auto.json", "docs/examples/ab/named.json", "docs/examples/ab/recheck.json",
                         "docs/examples/ab/selection.json", "tools/large_report.py",
                         "docs/examples/ab/large.json", "docs/examples/ab/descriptions.json"):
                shutil.copyfile(ROOT / path, root / path)
            command = [sys.executable, "-I", "-B", "tools/sync_prompts.py"]
            subprocess.run(command, cwd=root, capture_output=True, check=True)
            bundle = root / "skills" / "codex-fit-explain-diff"
            target = bundle / "SKILL.md"
            original = (ROOT / "skills/codex-fit-explain-diff/SKILL.md").read_bytes()
            self.assertEqual(target.read_bytes(), original)
            edited = original + b"\n"
            target.write_bytes(edited)
            stale = root / "docs" / "REPORT.md"
            stale.write_bytes(b"edited")
            (root / "docs" / "REPORT.en.md").unlink()
            catalog = root / "recipes" / "README.md"
            catalog.write_bytes(b"edited")
            profile = root / "recipes/profiles/game-development.ru.md"
            profile.write_bytes(b"edited")
            doc = root / "README.md"
            doc.write_text(doc.read_text(encoding="utf-8").replace("Pick all the Codex Fit", "Select all the Codex Fit", 1), encoding="utf-8")
            result = subprocess.run([*command, "--check"], cwd=root, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(target.read_bytes(), edited)
            self.assertIn(b"REPORT.md", result.stderr)
            self.assertIn(b"REPORT.en.md", result.stderr)
            self.assertIn(b"Codex-Fit.html", result.stderr)
            self.assertIn(b"README.md", result.stderr)
            self.assertEqual(catalog.read_bytes(), b"edited")
            self.assertIn(b"recipes/profiles/game-development.ru.md", result.stderr)
            self.assertEqual(profile.read_bytes(), b"edited")
            self.assertEqual(stale.read_bytes(), b"edited")
            self.assertFalse((root / "docs" / "REPORT.en.md").exists())
            subprocess.run(command, cwd=root, capture_output=True, check=True)
            self.assertEqual(target.read_bytes(), edited)
            self.assertFalse((root / "recipes/diff.en.md").exists())
            (bundle / "unexpected.txt").write_text("stray file", encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, cwd=root, capture_output=True).returncode, 0)
            self.assertEqual(target.read_bytes(), edited)

    def test_legacy_launchers_are_opt_in_and_reversible(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for item in ("tools", "recipes", "skills"):
                shutil.copytree(ROOT / item, root / item)
            python = [sys.executable, "-I", "-B"]
            def run(*args, code=0):
                result = subprocess.run(args, cwd=root, capture_output=True, timeout=20)
                self.assertEqual(result.returncode, code, result.stderr)
                return result.stdout
            setup = [*python, "tools/sync_prompts.py", "--legacy-commands"]
            old = root / "scripts"
            for lang in ("en", "ru"):
                self.assertIn(b"codex-fit-analyze-logs", run(*python, "tools/recipes.py", "catalog", "--lang", lang))
            self.assertFalse(old.exists())
            run(*setup, "enable")
            run(*setup, "enable")
            self.assertEqual(len(list(old.glob("*.py"))), 18)
            self.assertEqual(len(list(old.glob("*.cjs"))), 3)
            for lang in ("en", "ru"):
                args = ["catalog", "--lang", lang, "--profile", "game-development"]
                self.assertEqual(run(*python, "scripts/recipes.py", *args), run(*python, "tools/recipes.py", *args))
            if shutil.which("node"):
                self.assertEqual(run("node", "scripts/compare.cjs", "--demo"), run("node", "tools/compare.cjs", "--demo"))
                for name in ("maintenance.cjs", "usage.cjs"):
                    run("node", "-e", f"require('node:assert').strictEqual(require('./scripts/{name}'), require('./tools/{name}'))")
            script = old / "recipes.py"
            original = script.read_bytes()
            script.write_bytes(b"edited")
            for action in ("enable", "undo"):
                run(*setup, action, code=2)
                self.assertEqual(script.read_bytes(), b"edited")
                self.assertEqual(len(list(old.iterdir())), 22)
            script.write_bytes(original)
            extra = old / "my-script.py"
            extra.write_bytes(b"mine")
            run(*setup, "undo", code=2)
            self.assertEqual(extra.read_bytes(), b"mine")
            extra.unlink()
            run(*setup, "undo")
            run(*setup, "undo")
            self.assertFalse(old.exists())

    def test_picker_rejects_missing_or_duplicated_groups(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        for broken in (page.replace('id="group-code"', 'id="group-debug"'),
                       page.replace('id="group-code"', 'id="no-group"')):
            with self.assertRaisesRegex(ValueError, "group"):
                sync_prompts.render(broken)

    def test_offline_picker_matches_every_skill_and_profile(self):
        page = sync_prompts.PAGE.read_text(encoding="utf-8")
        def payload(name):
            return json.loads(re.search(rf"^const {name} = (.*);$", page, re.M).group(1))
        skills = payload("recipeFiles")
        self.assertEqual(len(skills), 33)
        self.assertEqual(skills, sync_prompts.read_recipes())
        self.assertEqual(payload("recipeProfiles"), {"game-development": ["task", "tune", "replay", "audit"]})
        self.assertEqual(sync_prompts.render(page), page)

    def test_planning_skills_are_chat_only_in_both_languages(self):
        catalog = sync_prompts.read_recipes()
        for key, suffix in (("task", "check-task"), ("handoff", "prepare-handoff"),
                            ("parallel", "plan-parallel-work"), ("tune", "tune-parameters"),
                            ("audit", "audit-features"), ("replay", "compare-replays")):
            with self.subTest(key=key):
                self.assertEqual(catalog[key]["name"], "codex-fit-" + suffix)
                self.assertIn("Do not access other chats, use tools, run commands, edit files, "
                              "make network requests or launch subagents.", catalog[key]["en"])
                self.assertIn("Не читай другие чаты, не используй инструменты, не запускай команды "
                              "и субагентов, не меняй файлы и не делай сетевых запросов.", catalog[key]["ru"])

    def test_quality_checks_distinguish_missing_evidence_and_unstable_runs(self):
        pairs = sync_prompts.read_recipes()
        for key, en, ru in (
                ("task", ("stay intact", "avoid", "out of scope"), ("сохраниться", "избегать", "вне задачи")),
                ("audit", ("verified", "failed", "unverified"), ("подтверждено", "нарушено", "не проверено")),
                ("replay", ("two matching", "unstable", "tolerance"), ("два совпавших", "нестабильность", "допуск"))):
            for lang, terms in (("en", en), ("ru", ru)):
                for term in terms:
                    with self.subTest(key=key, lang=lang, term=term):
                        self.assertIn(term, pairs[key][lang].lower())

    def test_recipe_integrity(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            shutil.copytree(ROOT / "recipes", root / "recipes")
            shutil.copytree(ROOT / "skills", root / "skills")
            sample = root / "skills/codex-fit-test-form/SKILL.md"
            good = sample.read_text(encoding="utf-8")
            with patch.object(sync_prompts, "ROOT", root):
                self.assertEqual(len(sync_prompts.read_recipes()), 33)
                for bad in (good.replace("test-form", "new-name"), good.replace("**Check**", ""),
                            good.replace("**Skip**", ""), good.replace("**Bad**", ""), good.replace("**Good**", ""),
                            good.replace("description: ", "description: key: "),
                            good.replace("\n", "\r\n"), good + "extra\n" * 25, good + "\x60\x60\x60\n"):
                    sample.write_text(bad, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        sync_prompts.read_recipes()
                sample.unlink()
                with self.assertRaises(ValueError):
                    sync_prompts.read_recipes()

    def test_first_prompt_uses_only_the_matching_catalog_and_stops_for_selection(self):
        for lang, terms in (
                ("ru", ["все нужные навыки и инструменты", "Покажи план", "без моего согласия ничего не меняй"]),
                ("en", ["all the Codex Fit skills and tools", "Show me the plan", "wait for my approval"])):
            text = sync_prompts.welcome_prompt(lang)
            self.assertLessEqual(len(text), 260)
            self.assertLessEqual(len(text.splitlines()), 3)
            for word in terms:
                self.assertIn(word, text)
            for term in ["AGENTS.md", "config.toml", "up to 3", "до 3", "codex-fit-", "SKILL.md", "START.md", "REPORT", "## ", "install/update"]:
                self.assertNotIn(term, text)
            catalog = sync_prompts.INSTALLER["catalog"](lang)
            for rule in (("не открывай проекты", "не раскрывай секреты", "не запускай код", "отдельно", "отмен")
                         if lang == "ru" else ("stay out of projects", "expose secrets", "run code", "separate approval", "undo")):
                self.assertIn(rule, catalog.lower())
            self.assertEqual((ROOT / "recipes" / sync_prompts.CATALOGS[lang]).read_bytes(),
                             sync_prompts.INSTALLER["catalog"](lang).encode("utf-8"))

    def test_short_picker_is_independent_of_standalone_guides(self):
        for lang, suffix in (("ru", ""), ("en", ".en")):
            brief = sync_prompts.BRIEF[lang]
            self.assertLessEqual(len(brief), 240)
            self.assertEqual(re.findall(r"^## (\d+)\.", brief, re.M), ["1", "2", "3"])
            self.assertIn("Без запуска" if lang == "ru" else "No recipe execution", brief)
            self.assertIn("Остановись" if lang == "ru" else "Stop there", brief)
            for source in ("START", "REPORT"):
                self.assertNotIn(brief, (ROOT / "docs" / f"{source}{suffix}.md").read_text(encoding="utf-8"))

    def test_readmes_link_every_recipe_and_document_real_install_targets(self):
        names = sync_prompts.INSTALLER["NAMES"]
        for lang, suffix in (("ru", ""), ("en", ".en")):
            readme = (ROOT / sync_prompts.CATALOGS[lang]).read_text(encoding="utf-8")
            section = readme.split('<a id="recipes"></a>')[1].split('<a id="faq"></a>')[0]
            paths = re.findall(r"\]\(((?:recipes|skills)/[^)]+)\)", section)
            expected = {k: (f"recipes/{k}.md" if lang == "ru" else f"skills/codex-fit-{v}/SKILL.md")
                        for k, v in names.items()}
            self.assertCountEqual(expected.values(), [p for p in paths if not p.startswith("recipes/README")])
            guide = (ROOT / f"docs/recipes{suffix}.md").read_text(encoding="utf-8")
            for key, name in names.items():
                self.assertIn(f"](../{expected[key]}) | `{key}` | `$codex-fit-{name}`", guide)
            for doc in (guide, section):
                self.assertIn(f"plan --lang {lang} --global logs", doc)
                self.assertIn("npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs -a codex", doc)
            self.assertIn("tree/main/skills/codex-fit-analyze-logs", guide)

    def test_catalog_matches_every_skill_folder_and_language(self):
        pairs = sync_prompts.read_recipes()
        self.assertEqual({name + ".md" for name in pairs} | set(sync_prompts.CATALOGS.values()),
                         {path.name for path in (ROOT / "recipes").glob("*.md")})
        for key, pair in pairs.items():
            name = "codex-fit-" + sync_prompts.INSTALLER["NAMES"][key]
            self.assertEqual(pair["name"], name)
            folder = ROOT / "skills" / name
            self.assertEqual(list(folder.iterdir()), [folder / "SKILL.md"])
            self.assertEqual((folder / "SKILL.md").read_bytes(), pair["en"].encode("utf-8"))
            for lang in ("ru", "en"):
                self.assertIn(f"\nname: {name}\ndescription: ", pair[lang])
                self.assertLessEqual(len(pair[lang].splitlines()), 25)
