"""Offline regression tests. Run from repository root with unittest discover."""
import json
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
from scripts import profile
from examples import log_demo


class FitTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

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
        out = subprocess.check_output([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"), str(self.root)])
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
                    [sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"), *args],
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
            [sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"),
             "--global", str(self.root)], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)

    def test_three_starting_prompts(self):
        for path in ["README.md", "docs/english.md"]:
            doc = (ROOT / path).read_text(encoding="utf-8")
            prompts = re.findall(r"```text\n(.*?)\n```", doc, re.S)
            self.assertEqual(len(prompts), 3)
            for prompt, scope in zip(prompts, ("Глобально", "Только этот проект", "Оба")):
                self.assertIn("«" + scope + "»", prompt)
                self.assertIn("https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.md", prompt)

    def test_hints(self):
        info = " ".join(profile.hints({"logs": 1, "dotnet": 2, "web": 3}, ["rg"], 1))
        for word in ("памяти", "rg", "парсером", "C#", "браузере"):
            self.assertIn(word, info)
        self.assertIn("неизвестен", profile.hints({}, [], None)[0])

    def test_log_evidence(self):
        data = log_demo.run()
        self.assertEqual(data["input_utf8"], 316779)
        self.assertEqual(data["output_utf8"], 59)
        self.assertEqual(data["result"]["ids"], [1, 5000, 10000])
        self.assertEqual(data["result"]["counts"], {"E_IO": 2, "E_Карта": 1})

    def test_embedded_instruction(self):
        page = (ROOT / "Codex-Fit.html").read_text(encoding="utf-8")
        payload = re.search("const base = (.*);", page).group(1)
        self.assertEqual(json.loads(payload), (ROOT / "START.md").read_text(encoding="utf-8"))
        self.assertIn("connect-src 'none'", page)

    def test_documents(self):
        for path in ROOT.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            for url in re.findall(r'\]\(([^)]+)\)', content):
                if url.startswith(("https://", "#")):
                    continue
                self.assertTrue((path.parent / url.split("#")[0]).is_file(), (path, url))
        for item in (ROOT / "assets").glob("*.svg"):
            ET.parse(item)


if __name__ == "__main__":
    unittest.main()
