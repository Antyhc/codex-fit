"""Small public entry point and visual design checks. See also tests/browser.cjs."""
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://codex-fit.aheadiguana64.chatgpt.site/#"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class PublicInterfaceTests(unittest.TestCase):
    def test_both_languages_start_online_without_an_install(self):
        for lang, suffix, image, copy in [
            ("ru", ".ru", "cover-ru.svg", "Скопировать запрос"),
            ("en", "", "cover.svg", "Copy prompt"),
        ]:
            with self.subTest(lang=lang):
                doc = read("README" + suffix + ".md")
                intro = doc.split("<details>", 1)[0]
                self.assertIn("](assets/" + image + ")](" + SITE + lang + ")", intro)
                self.assertGreaterEqual(intro.count("](" + SITE + lang + ")"), 2)
                self.assertIn(copy, intro)
                self.assertIn(copy, read("Codex-Fit.html"))
                self.assertEqual(intro.count("```"), 2)
                self.assertIn("```text\n", intro)
                self.assertLess(intro.index("```text"), intro.index("assets/"))
                self.assertIn("](%s%s-recipes)" % (SITE, lang), doc)
                for section in ("usage", "settings", "share", "advanced", "help", "usage-demo", "settings-demo"):
                    self.assertIn("](" + SITE + lang + "-" + section + ")", doc)
                for path in ["docs/verification.md", "docs/design.md", "Codex-Fit.html"]:
                    self.assertIn("](" + path, doc)
                svg = ElementTree.parse(ROOT / "assets" / image)
                self.assertTrue(svg.find("{http://www.w3.org/2000/svg}title").text)
                self.assertFalse(any(el.tag.endswith(("image", "script")) for el in svg.iter()))

    def test_interface_handoff(self):
        page = read("Codex-Fit.html")
        for control in ["qGlobal", "qProject", "qBoth", "quickCopy", "customize", "toQuick"]:
            self.assertRegex(page, rf'<button [^>]*id="{control}"')
        self.assertIn('for="quickTask"', page)
        self.assertRegex(page, r'<textarea [^>]*id="qOut"[^>]* readonly')
        self.assertIn('id="copyStatus" role="status"', page)
        self.assertIn('id="setup" hidden', page)
        self.assertIn("prefers-reduced-motion", page)
        self.assertIn(":focus-visible", page)
        self.assertIn("forced-colors", page)

    def test_design_sources_and_review(self):
        guide = read("docs/design.md")
        for host in ["developer.apple.com", "m3.material.io", "fluent2.microsoft.design",
                     "carbondesignsystem.com", "atlassian.design", "ant.design", "w3.org"]:
            self.assertRegex(guide, r"https://(?:www\.)?" + re.escape(host) + "/")
        for path in ["AGENTS.md", "CONTRIBUTING.md", ".github/pull_request_template.md"]:
            self.assertIn("docs/design.md", read(path))
