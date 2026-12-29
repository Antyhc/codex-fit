"""Run plan, enable and undo only in synthetic homes and project folders."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
import runpy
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
        self.assertNotIn(b"private-edit", result.stdout + result.stderr)
        self.assertNotIn(str(self.root).encode(), result.stdout + result.stderr)
        self.assertNotIn(self.home.name.encode(), result.stdout + result.stderr)
        self.assertNotIn(self.project.name.encode(), result.stdout + result.stderr)
        return (result.stderr if code else result.stdout).decode("utf-8")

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

    def test_update_one_skill_requires_explicit_undo_of_its_unmodified_copy(self):
        module = runpy.run_path(str(SCRIPT))
        folder = self.home / LOGS
        folder.mkdir(parents=True)
        old = (ROOT / "recipes/logs.md").read_bytes() + b"\nPrevious release.\n"
        (folder / "SKILL.md").write_bytes(old)
        (folder / module["RECEIPT"]).write_bytes(module["receipt"](folder, "logs", "ru", old))
        self.call("enable", "form")
        check = self.call("updates")
        self.assertIn("logs (ru) · Есть отличия", check)
        self.assertIn("form (ru) · Совпадает", check)
        self.assertIn("--diff logs", check)
        self.assertNotIn("Previous release", check)
        diff = self.call("updates", "--diff", "logs", lang="en")
        self.assertIn("logs (ru) · Different", diff)
        self.assertIn("-Previous release.", diff)
        self.assertNotIn("form (", diff)
        self.assertEqual((folder / "SKILL.md").read_bytes(), old)
        for action in ("plan", "enable"):
            self.call(action, "logs", code=1)
            self.assertEqual((folder / "SKILL.md").read_bytes(), old)
        self.call("undo", "logs")
        self.assertIn("Будет создан", self.call("plan", "logs"))
        self.call("enable", "logs")
        self.assertEqual((folder / "SKILL.md").read_bytes(), (ROOT / "recipes/logs.md").read_bytes())
        self.assertTrue((self.home / FORM / "SKILL.md").exists())

    def test_update_check_has_no_side_effects_and_stays_in_scope(self):
        self.assertIn("не найдены", self.call("updates"))
        self.assertEqual(list(self.home.iterdir()), [])
        self.call("enable", "logs", lang="en", project=True)
        self.call("enable", "form")
        result = self.call("updates", lang="ru", project=True)
        self.assertIn("logs (en) · Совпадает", result)
        self.assertNotIn("form (", result)
        self.assertNotIn("logs (", self.call("updates"))
        self.call("updates", "--diff", "logs", code=1)

    def test_diff_of_chat_copy_requires_original_hash(self):
        folder = self.home / LOGS
        folder.mkdir(parents=True)
        skill = folder / "SKILL.md"
        data = (ROOT / "recipes/logs.en.md").read_bytes()
        skill.write_bytes(data)
        self.assertIn("logs (en) · Совпадает", self.call("updates"))
        previous = data + b"Old text.\x1b[31m\n"
        skill.write_bytes(previous)
        stamp = sha256(previous).hexdigest().upper()
        result = self.call("updates", "--diff", "logs", lang="en")
        self.assertIn("no receipt", result)
        self.assertNotIn("Old text", result)
        diff = self.call("updates", "--diff", "logs", "--sha256", stamp, lang="en")
        self.assertIn(r"-Old text.\x1b[31m", diff)
        self.assertNotIn("\x1b", diff)
        self.assertEqual(list(folder.iterdir()), [skill])
        skill.write_bytes(previous + b"private-edit")
        self.call("updates", "--diff", "logs", "--sha256", stamp, lang="en", code=1)

    def test_updates_never_show_edited_moved_or_ambiguous_files(self):
        self.call("enable", "logs")
        folder = self.home / LOGS
        shutil.copytree(folder, self.project / LOGS)
        self.call("updates", "--diff", "logs", project=True, code=1)
        extra = folder / "notes"
        extra.write_bytes(b"private-edit")
        self.call("updates", code=1)
        extra.unlink()
        skill = folder / "SKILL.md"
        modified = skill.read_bytes() + b"private-edit"
        skill.write_bytes(modified)
        self.call("updates", "--diff", "logs", code=1)
        self.call("updates", "--diff", "logs", "--sha256", sha256(modified).hexdigest(), code=1)
        self.assertEqual(skill.read_bytes(), modified)

    def test_updates_arguments_cannot_enable_or_remove_skills(self):
        for inputs in (("updates", "logs"), ("updates", "--diff", "bad"), ("updates", "--sha256", "0"*64),
                       ("updates", "--diff", "logs", "--sha256", "bad"), ("enable", "--diff", "form", "logs"),
                       ("undo", "logs", "--sha256", "0"*64)):
            self.call(*inputs, code=2)
        self.assertEqual(list(self.home.iterdir()), [])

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
        self.call("updates", code=1)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_plan_paths_commands_and_invocation(self):
        plan = self.call("plan", "logs", "trace")
        self.assertIn("План без записи", plan)
        self.assertIn("Будет создан · ~/.agents/skills/codex-fit-analyze-logs/SKILL.md", plan)
        self.assertIn("Результат · общее число ошибок", plan)
        self.assertIn("$codex-fit-analyze-logs Сгруппируй ошибки в app.log по коду.", plan)
        self.assertIn("$codex-fit-debug-stacktrace", plan)
        self.assertIn(".codex-fit.json", plan)
        for action in ("enable", "undo"):
            self.assertIn(f"scripts/recipes.py {action} --lang ru --global logs trace", plan)
        self.assertEqual(list(self.home.iterdir()), [])
        local = self.call("plan", "coverage", project=True, lang="en")
        self.assertIn("Will create · <project>/.agents/skills/codex-fit-check-test-coverage/SKILL.md", local)
        self.assertIn('undo --lang en --project "<project path>" coverage', local)
        self.assertIn("Result · covered behavior", local)
        self.assertIn("$codex-fit-check-test-coverage Do tests check the new price limit?", local)
        self.assertNotIn("--global", local)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_undo_instructions_only_cover_new_copies(self):
        self.call("enable", "logs")
        for action in ("plan", "enable"):
            output = self.call(action, "logs", "form")
            self.assertIn("Уже есть", output)
            self.assertIn("$codex-fit-test-form", output)
            self.assertIn("undo --lang ru --global form", output)
            self.assertNotIn("--global logs", output)
        self.assertNotIn(" undo ", self.call("plan", "logs"))
        self.assertIn("codex-fit-analyze-logs", self.call("enable", "logs", lang="en", code=1))

    def test_plan_distinguishes_existing_and_new_skills(self):
        self.call("enable", "diff")
        plan = self.call("plan", "diff", "unused")
        self.assertIn("новых навыков 1 из 2", plan)
        self.assertIn("1. ", plan)
        self.assertIn("(diff)", plan)
        self.assertIn("2. ", plan)
        self.assertIn("(unused)", plan)
        self.assertIn("enable --lang ru --global unused", plan)
        self.assertIn("undo --lang ru --global unused", plan)
        self.assertNotIn("--global diff", plan)
        self.assertIn("Установка не нужна", self.call("plan", "diff"))
        self.assertFalse((self.home / ".agents/skills/codex-fit-find-unused-code").exists())

    def test_all_recipes_in_batches_in_a_profile_and_a_project(self):
        module = runpy.run_path(str(SCRIPT))
        names = module["NAMES"]
        self.assertEqual(len(names), 27)
        self.assertEqual(module["EXAMPLES"].keys(), names.keys())
        keys = list(names)
        for lang, suffix, project in (("ru", ".md", False), ("en", ".en.md", True)):
            base = (self.project if project else self.home) / ".agents/skills"
            for start in range(0, len(keys), 3):
                batch = keys[start:start + 3]
                with self.subTest(lang=lang, batch=batch):
                    options = dict(lang=lang, project=project)
                    plan = self.call("plan", *batch, **options)
                    marker = "  Результат · " if lang == "ru" else "  Result · "
                    results = [line[len(marker):] for line in plan.splitlines() if line.startswith(marker)]
                    self.assertEqual(len(results), len(batch))
                    self.assertTrue(all(1 <= len(line) <= 140 for line in results))
                    self.assertFalse(list(base.glob("*/SKILL.md")))
                    self.call("enable", *batch, **options)
                    folders = {"codex-fit-" + names[key] for key in batch}
                    self.assertEqual({p.name for p in base.iterdir()}, folders)
                    for key in batch:
                        name = "codex-fit-" + names[key]
                        self.assertRegex(plan, rf"\${name} [^\r\n]+")
                        self.assertIn(f".agents/skills/{name}/SKILL.md", plan)
                        source = ROOT / "recipes" / (key + suffix)
                        self.assertEqual((base / name / "SKILL.md").read_bytes(), source.read_bytes())
                    self.call("undo", *batch, **options)
                    self.assertFalse(list(base.iterdir()))

    def test_all_skill_names_and_bilingual_headers(self):
        script = runpy.run_path(str(SCRIPT))
        names, metadata = script["NAMES"], script["metadata"]
        self.assertEqual(len(set(names.values())), len(names))
        for key, suffix in names.items():
            for language in ("", ".en"):
                raw = (ROOT / "recipes" / (key + language + ".md")).read_text(encoding="utf-8")
                name, description = metadata(key, raw)
                self.assertEqual(name, "codex-fit-" + suffix)
                self.assertTrue(description)
        for invalid in ("", " ", "true", "- list", "value: field", "summary # part", "x\nname: duplicate"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                metadata("logs", f"---\nname: codex-fit-analyze-logs\ndescription: {invalid}\n---\n\n# Logs")
        with self.assertRaises(ValueError):
            metadata("form", (ROOT / "recipes/logs.md").read_text(encoding="utf-8"))
