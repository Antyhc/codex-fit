"""Offline regression tests. Run from repository root with unittest discover."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import build_site, profile, sync_prompts
from docs.examples import log_demo


class FitTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        home = self.root / ".home"
        home.mkdir()
        profile_env = patch.dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                                 CODEX_HOME=str(home / ".codex"))
        profile_env.start()
        self.addCleanup(profile_env.stop)

    def test_project_and_exclusions(self):
        for name in ["Локальный проект/One.cs", "test.xml", ".env", "node_modules/c.ts",
                     ".git/settings.json", "obj/Part.cs", "venv/lib.py", "PROJECT.CSPROJ"]:
            f = self.root / name
            f.parent.mkdir(exist_ok=True, parents=True)
            f.write_bytes(b"fixture")
        data = profile.inspect_project(self.root)
        self.assertEqual(data["signals"], {"dotnet": 2, "xml": 1})
        self.assertFalse(data["partial"])

    def test_no_traversal_by_link(self):
        original = self.root / "other"
        original.mkdir()
        (original / "test.ts").touch()
        project = self.root / "selected"
        project.mkdir()
        try:
            (project / "link").symlink_to(original, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are unavailable")
        self.assertEqual(profile.inspect_project(project)["signals"], {})
        with self.assertRaises(ValueError):
            profile.allowed_root(project / "link")

    def test_no_file_reads(self):
        (self.root / "hidden.log").write_bytes(b"NO_READ")
        with patch("builtins.open", side_effect=AssertionError), patch("pathlib.Path.open", side_effect=AssertionError):
            self.assertEqual(profile.inspect_project(self.root)["signals"], {"logs": 1})

    def test_limits(self):
        for n in range(10):
            (self.root / f"{n}.py").touch()
        info = profile.inspect_project(self.root, 5)
        self.assertEqual(info["entries_seen"], 5)
        self.assertTrue(info["partial"])
        deep = self.root / "a/b/c/d/e"
        deep.mkdir(parents=True)
        (deep / "ignore.ts").touch()
        self.assertNotIn("web", profile.inspect_project(self.root)["signals"])

    def test_root_rejection(self):
        for path in (Path.home(), Path.cwd().anchor):
            with self.assertRaises(ValueError):
                profile.allowed_root(path)

    def test_summary_is_anonymous(self):
        (self.root / "private-name-9001.py").write_text("private-contents-9002")
        out = subprocess.check_output([sys.executable, "-I", "-B", str(ROOT / "tools/profile.py"), str(self.root)])
        self.assertEqual(json.loads(out)["signals"], {"python": 1})
        self.assertEqual(json.loads(out)["scope"], "project")
        self.assertTrue(json.loads(out)["project_scanned"])
        for word in (b"private", self.root.name.encode()):
            self.assertNotIn(word, out)

    def test_global_without_project(self):
        (self.root / "sample.py").write_text("nothing here")
        for args in ([], ["--global"]):
            with self.subTest(args=args):
                result = subprocess.check_output(
                    [sys.executable, "-I", "-B", str(ROOT / "tools/profile.py"), *args],
                    cwd=self.root)
                data = json.loads(result)
                self.assertEqual(data["scope"], "global")
                self.assertFalse(data["project_scanned"])
                self.assertEqual(data["entries_seen"], 0)
                self.assertEqual(data["signals"], {})

    def test_global_never_calls_project_scan(self):
        with patch.object(sys, "argv", ["profile.py", "--global"]), \
                patch.object(profile, "inspect_project", side_effect=AssertionError), \
                patch.object(profile, "allowed_root", side_effect=AssertionError), \
                patch("builtins.print"):
            profile.main()

    def test_global_with_directory_rejected(self):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(ROOT / "tools/profile.py"),
             "--global", str(self.root)], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)

    def test_three_starting_prompts(self):
        for name, start, labels in [
            ("README.ru.md", "REPORT.md", ("«Глобально»", "«Только этот проект»", "«Оба»")),
            ("README.md", "REPORT.en.md", ("Global mode", "Project only mode", "Both mode")),
        ]:
            doc = (ROOT / name).read_text(encoding="utf-8")
            prompts = re.findall(r"```text\n(.*?)\n```", doc.split('<a id="offline">')[1], re.S)
            self.assertEqual(len(prompts), 3)
            for prompt, scope in zip(prompts, labels):
                self.assertIn(scope, prompt)
                self.assertIn("Report only" if ".en." in start else "Только отчёт", prompt)
                self.assertNotRegex(prompt, r"/main/(?:docs/)?START")
                self.assertIn("https://raw.githubusercontent.com/Antyhc/codex-fit/main/docs/" + start, prompt)
            self.assertIn(f"[{start}](docs/{start})", doc)
            self.assertEqual(re.findall(r"^## (\d+)\.", (ROOT / "docs" / start).read_text(encoding="utf-8"), re.M), list("123"))
            self.assertIn("LICENSE", doc)

    def test_prompt_contract(self):
        for name, words in [
            ("START.md", ("Только отчёт", "дождись", "откат", "не публикуй")),
            ("START.en.md", ("Report only", "wait for", "rollback", "publish")),
        ]:
            guide = (ROOT / "docs" / name).read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"^## (\d+)\.", guide, re.M), list("12345"))
            self.assertLess(guide.index(words[0]), guide.index("## 1."))
            for phrase in (*words, "npm", "pip", "cargo", "install/update", "PATH", "changes.md", "SHA256SUMS", "CODEX_HOME", "AGENTS.override.md", "config.toml", "MCP"):
                self.assertIn(phrase.casefold(), guide.casefold())
            self.assertNotRegex(guide, r"https?://")

    def test_hints(self):
        info = " ".join(profile.hints({"logs": 1, "dotnet": 2, "web": 3}, ["rg"], 1))
        for word in ("памяти", "rg", "парсером", "C#"):
            self.assertIn(word, info)
        self.assertNotIn("браузер", info)
        self.assertIn("неизвестен", profile.hints({}, [], None)[0])

    def test_log_evidence(self):
        data = log_demo.run()
        self.assertEqual(data["input_utf8"], 316779)
        self.assertEqual(data["output_utf8"], 59)
        self.assertEqual(data["result"]["ids"], [1, 5000, 10000])
        self.assertEqual(data["result"]["counts"], {"E_IO": 2, "E_Карта": 1})

    def test_embedded_instruction(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        self.assertEqual(sync_prompts.render(page), page)
        for key, path in (("base", "START.md"), ("englishBase", "START.en.md")):
            payload = re.search(rf"^const {key} = (.*);$", page, re.M).group(1)
            self.assertEqual(json.loads(payload), (ROOT / "docs" / path).read_text(encoding="utf-8"))

    def test_broken_embedding_fails_closed(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        for broken in (page.replace("const base = ", "const missing = "),
                       page.replace('id="pick-trace"', 'id="pick-search"'),
                       page.replace('id="allow-coverage"', 'id="unlisted"'),
                       page.replace("const welcomePrompt = ", "const missingWelcome = "),
                       page.replace("const recipeBrief = ", "const wrongBrief = "),
                       page.replace("const recipeProfiles = ", "const wrongProfiles = "),
                       page.replace("// END FIT USAGE", "// END MISSING"),
                       page.replace("// END FIT MAINTENANCE", "// END MISSING"),
                       page + '\n// BEGIN FIT MAINTENANCE\n',
                       page + '\nconst englishBase = "";\n'):
            with self.assertRaises(ValueError):
                sync_prompts.render(broken)

    def test_usage_engine_is_in_sync(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        engine = (ROOT / "tools/usage.cjs").read_text(encoding="utf-8")
        self.assertIn(engine, page)
        self.assertEqual(sync_prompts.render(page.replace(engine, "stale\n")), page)
        self.assertIn('id="goUsage"', page)
        ids = re.findall(r'\bid="([^"]+)"', page)
        self.assertEqual(len(ids), len(set(ids)))

    def test_same_version_in_guides_and_readmes(self):
        for suffix, name, lang in (("", "README.ru.md", "ru"), (".en", "README.md", "en")):
            guide = (ROOT / "docs" / f"START{suffix}.md").read_text(encoding="utf-8")
            readme = (ROOT / name).read_text(encoding="utf-8")
            version = re.match(r"# Codex Fit (v[0-9]+\.[0-9]+\.[0-9]+) ", guide).group(1)
            self.assertIn(version, readme)
            cover = "docs/assets/cover.svg" if lang == "en" else "docs/assets/cover-ru.svg"
            self.assertLess(readme.index(cover), readme.index("<details>"))
            self.assertLess(readme.index(f"docs/assets/plan-{lang}.svg"), readme.index(f"docs/assets/builder-{lang}.webp"))
            self.assertIn("README.ru.md" if lang == "en" else "README.md", readme.splitlines()[2])
            self.assertEqual(readme.count("docs/assets/builder-"), 1)

    def test_first_visit_and_comparison(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        for name, lang, action, demo in (
            ("README.ru.md", "ru", "Расход токенов", "Посмотреть пример"),
            ("README.md", "en", "Token usage", "Try an example"),
        ):
            readme = (ROOT / name).read_text(encoding="utf-8")
            navigation = readme.splitlines()[2]
            self.assertIn("](#start)", navigation)
            self.assertIn(f"[{action}](#usage)", readme)
            first = readme.split("<details>", 1)[0]
            self.assertEqual(first.count("```"), 2)
            starter = sync_prompts.welcome_prompt(lang)
            self.assertIn(starter, first)
            self.assertIn("wait for my approval" if lang == "en" else "без моего согласия", starter)
            self.assertIn(f"](recipes/{name})", first.split("docs/assets/cover")[0])
            self.assertIn(f"docs/assets/plan-{lang}.svg", first)
            self.assertIn("can miss a step" if lang == "en" else "может пропустить шаг", first)
            self.assertIn("](#offline)", navigation)
            self.assertIn("Copy prompt" if lang == "en" else "Скопировать запрос", first)
            self.assertIn("```text", readme.split('<a id="offline">')[1])
            self.assertIn("archive/refs/heads/main.zip", readme)
            self.assertIn(f"docs/assets/usage-{lang}.webp", readme)
            self.assertIn("docs/usage.md", readme)
            self.assertIn(f"{action} → {demo}", readme)
            for label in (action, demo):
                self.assertIn(label, page)

    def test_maintenance_navigation_matches_builder(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        for name, lang, compare, share, download in (
            ("README.ru.md", "ru", "Изменения", "Поделиться", "Скачать файл · JSON"),
            ("README.md", "en", "Changes", "Share", "Save choice · JSON"),
        ):
            doc = (ROOT / name).read_text(encoding="utf-8")
            for label, anchor in ((compare, "settings"), (share, "share")):
                self.assertIn(f"[{label}](#{anchor})", doc)
            self.assertIn(download, doc)
            self.assertIn("той же вкладке" if lang == "ru" else "same browser tab", doc.lower())
            for label in (compare, share, download):
                self.assertIn(label, page)
            self.assertIn(f"docs/assets/maintenance-{lang}.webp", doc)
            self.assertIn("Codex-Fit-preferences.json", doc)
            self.assertIn("docs/maintenance.md", doc)

    def test_portable_and_private_formats_are_separate(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        engine = (ROOT / "tools/maintenance.cjs").read_text(encoding="utf-8")
        self.assertIn(engine, page)
        self.assertEqual(sync_prompts.render(page.replace(engine, "stale\n")), page)
        for key in ("goSettings", "goShare", "fileBefore", "fileAfter", "filePrefs", "prefOut"):
            self.assertIn(f'id="{key}"', page)
        self.assertIn("*.local.json", (ROOT / ".gitignore").read_text())

    def test_published_commands_work_in_a_fresh_zip(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        build_site.check_commands(page)
        for old, bad in (("tools/recipes.py", "scripts/recipes.py"),
                         ("tools/Codex-Fit.cmd", "tools/missing.cmd"),
                         ("tools/snapshot.py", "scripts/snapshot.py"),
                         ("tools/snapshot.py", "tools/missing.py")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                build_site.check_commands(page.replace(old, bad, 1))

    def test_site_contains_only_exact_builder_and_never_overwrites(self):
        folder = self.root / "sample"
        args = [sys.executable, "-I", "-B", ROOT / "tools/build_site.py", folder]
        subprocess.run(args, cwd=self.root, capture_output=True, check=True)
        page = folder / "index.html"
        self.assertEqual(list(folder.iterdir()), [page])
        self.assertEqual(page.read_bytes(), (ROOT / "Codex-Fit.html").read_bytes())
        page.write_text("keep")
        self.assertNotEqual(subprocess.run(args, cwd=self.root, capture_output=True).returncode, 0)
        self.assertEqual(page.read_text(), "keep")

    def test_version_mismatch_is_rejected(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        valid = (ROOT / "docs" / "START.md").read_text(encoding="utf-8")
        for heading in ("# Codex Fit", "# Codex Fit v1.2.4 · Demo"):
            with patch.object(Path, "read_text", side_effect=[valid, heading + "\n" + valid.split("\n", 1)[1]]):
                with self.assertRaisesRegex(ValueError, "matching Codex Fit"):
                    sync_prompts.render(page)

    def test_builder_needs_no_network(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        for directive in ("default-src 'none'", "connect-src 'none'", "base-uri 'none'",
                          "form-action 'none'"):
            self.assertIn(directive, page)
        # Only an explicit user click may open the source ZIP. Never auto-load it.
        archive = 'href="https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip"'
        self.assertEqual(page.count('<a class="zipLink" ' + archive), 1)
        page = page.replace(archive, "", 1)
        # Catalog URLs appear once as inert plain text in the copied message.
        payload = re.search(r"^const welcomePrompt = (.+);$", page, re.M).group(1)
        for lang, prompt in json.loads(payload).items():
            self.assertEqual(prompt, sync_prompts.welcome_prompt(lang))
            self.assertEqual(re.findall(r"https?://\S+", prompt),
                             ["https://github.com/Antyhc/codex-fit/blob/main/recipes/" + sync_prompts.CATALOGS[lang]])
        page = page.replace(payload, "", 1)
        self.assertNotRegex(page, r"(?i)https?:|@import|<link\b|\s(?:src|srcset|action)\s*=|\burl\s*\(")
        self.assertNotRegex(page, r"\b(fetch|XMLHttpRequest|sendBeacon|WebSocket|EventSource|import)\s*\(")
        self.assertEqual(page.count("<script>"), 1)
        self.assertNotRegex(page, r"localStorage|sessionStorage|indexedDB|document\.cookie")

    def test_documents(self):
        for path in ROOT.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            links = re.findall(r'\]\(([^)]+)\)', content)
            links.extend(re.findall(r"""<img\b[^>]*\bsrc=["']([^"']+)["']""", content, re.I))
            for url in links:
                if url.startswith("https://"):
                    continue
                name, _, anchor = url.partition("#")
                target = path.parent / name if name else path
                self.assertTrue(target.is_file(), (path, url))
                if anchor:
                    self.assertIn(f'id="{anchor}"', target.read_text(encoding="utf-8"), url)
        for item in (ROOT / "docs" / "assets").glob("*.svg"):
            ET.parse(item)


if __name__ == "__main__":
    unittest.main()
