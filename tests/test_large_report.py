"""Cross-check published measurements without calling Codex."""
from pathlib import Path
import json
import runpy
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
report = runpy.run_path(str(ROOT / "scripts/large_report.py"))["report"]


def load(name="large"):
    return json.loads((ROOT / "docs/examples/ab" / (name + ".json")).read_text(encoding="utf-8"))


class ReportTests(unittest.TestCase):
    def test_published_runs(self):
        allowed = set(("task trial order arm conditions version model effort duration_ms changed forbidden "
                       "calls usage status activation quality shell_ok git_evidence answer_ok helper_ok").split())
        for series, arms in [("large", "ABCD"), ("descriptions", "BC")]:
            rows = load(series)
            self.assertEqual(len(rows), len(arms) * 6)
            for r in rows:
                self.assertEqual(set(r), allowed)
                self.assertRegex(r["conditions"], "^[a-f0-9]{64}$")
                self.assertEqual(set(r["usage"]), {"input_tokens", "cached_input_tokens",
                                                  "output_tokens", "reasoning_output_tokens"})
                self.assertFalse(r["changed"] or r["forbidden"])
                self.assertEqual(r["helper_ok"], r["arm"] == "D")
            result = report(rows, series == "descriptions")
            for name, stats in result["pairs"].items():
                self.assertEqual(stats["all"]["pairs"], 6)
                self.assertEqual([stats[k]["pairs"] for k in (name, name[::-1])], [3, 3])
                for arm, total in zip(name, stats["all"]["total"]):
                    self.assertEqual(total, sum(r["usage"]["input_tokens"] + r["usage"]["output_tokens"]
                                                for r in rows if r["arm"] == arm))
                    self.assertEqual(result["arms"][arm]["tokens"], total)
        ad = report(load())["pairs"]["AD"]
        self.assertEqual(ad["all"]["total"], [245162, 322944])
        self.assertEqual(ad["all"]["uncached"], [51316, 41529])
        self.assertEqual(ad["search"]["lower"], 2)

    def test_incomplete_pairs_and_bad_evidence(self):
        case = load()[:4]
        self.assertEqual(report(case[:3])["pairs"]["AD"]["all"]["pairs"], 0)
        for k, v in (("forbidden", True), ("answer_ok", False), ("changed", True),
                     ("version", "different"), ("usage", None)):
            rows = case[:-1] + [dict(case[-1], **{k: v})]
            pairs = report(rows)["pairs"]
            self.assertEqual(pairs["AD"]["all"]["pairs"], 0)
            self.assertEqual(pairs["BC"]["all"]["pairs"], 1)

    def test_contamination_and_invalid_order(self):
        rows = load()[:4]
        for data in ([dict(rows[0], activation="seen")], [dict(rows[0], helper_ok=True)],
                     rows[1:3], rows[:1] * 2):
            with self.assertRaises(ValueError):
                report(data)
        with self.assertRaises(ValueError):
            report(rows, True)

    def test_dry_runs(self):
        for tool, options in (("check_descriptions", []), ("compare_large", ["--descriptions"])):
            result = subprocess.check_output([sys.executable, "-I", "-B", ROOT / "scripts" / (tool + ".py"),
                                              "--codex", "not-a-program", *options])
            self.assertIn(b"Plan only", result)
