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
                self.assertIn("](docs/assets/" + image + ")](" + SITE + lang + ")", intro)
                self.assertGreaterEqual(intro.count("](" + SITE + lang + ")"), 2)
                self.assertIn(copy, intro)
                self.assertIn(copy, read("Codex-Fit.html"))
                self.assertEqual(intro.count("```"), 2)
                self.assertIn("```text\n", intro)
                self.assertLess(intro.index("```text"), intro.index("docs/assets/"))
                self.assertIn("](%s%s-recipes)" % (SITE, lang), doc)
                for section in ("usage", "settings", "share", "advanced", "help", "usage-demo", "settings-demo"):
                    self.assertIn("](" + SITE + lang + "-" + section + ")", doc)
                for path in ["docs/verification.md", "docs/design.md", "Codex-Fit.html"]:
                    self.assertIn("](" + path, doc)
                svg = ElementTree.parse(ROOT / "docs" / "assets" / image)
                self.assertTrue(svg.find("{http://www.w3.org/2000/svg}title").text)
                self.assertFalse(any(el.tag.endswith(("image", "script")) for el in svg.iter()))

    def test_status_and_examples_point_to_live_sources(self):
        flow = "https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml"
        self.assertIn("branches: [main]", read(".github/workflows/verify.yml"))
        for lang, suffix, guide in (("ru", ".ru", ""), ("en", "", ".en")):
            doc = read("README" + suffix + ".md")
            self.assertIn(f"]({flow}/badge.svg?branch=main&event=push)]({flow})", doc)
            self.assertIn("docs/benefits.md", doc.split("```text",1)[0])
            sample = doc.split('<a id="dialogue"></a>')[1].split('<a id="builder"></a>')[0]
            self.assertIn(f"docs/assets/plan-{lang}.svg", sample)
            for number in ("139 006" if lang == "ru" else "139,006", "35", "102"):
                self.assertIn(number, sample)
                self.assertIn(number, read("docs/benefits.md"))
            self.assertIn("E_Карта", read(f"docs/assets/plan-{lang}.svg"))
            install = read("docs/recipes" + guide + ".md")
            top = install.split("```", 1)[0]
            self.assertIn("[!WARNING]", top)
            for command in ("npx skills", "$skill-installer"):
                self.assertIn(command, top)
                self.assertIn(command, doc)
                self.assertIn(command, read("docs/CHANGELOG.md").split("## v1.5.0", 1)[0])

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
        for path in ["AGENTS.md", ".github/CONTRIBUTING.md", ".github/pull_request_template.md"]:
            self.assertIn("docs/design.md", read(path))
