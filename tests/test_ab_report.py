"""Anonymous examples for the paired report and the offline JS reader."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "ab_report.py"
module = runpy.run_path(str(SCRIPT))
summarize = module["summarize"]
export = module["export"]


def run(arm, trial=1, **overrides):
    data = dict(task="logs", trial=trial, arm=arm, order="AB" if trial % 2 else "BA",
                status="ok", quality="pass", activation="seen" if arm == "B" else "not_seen",
                version="1", model="demo", effort="low", conditions="fixture1",
                usage=dict(input_tokens=90 if arm == "A" else 60, cached_input_tokens=40,
                           output_tokens=10, reasoning_output_tokens=3, secret="DO_NOT_COPY"),
                duration_ms=1500, calls=0, command="DO_NOT_COPY")
    return {**data, **overrides}


class ReportTests(unittest.TestCase):
    def test_prepared_pairs_require_investigation_only_in_control(self):
        flags = dict(mode="prepared", source_ok=True, answer_ok=True, changed=False,
                     forbidden=False, activation="not_seen")
        a = run("A", calls=1, shell_ok=True, **flags)
        b = run("B", calls=0, shell_ok=False, **flags)
        self.assertEqual(summarize([a, b])["all"]["valid_pairs"], 1)
        self.assertEqual(module["group_runs"]([a, b])[("logs", 1)]["B"]["expected"], "off")
        for bad in [dict(calls=1), dict(shell_ok=True), dict(changed=True), dict(source_ok=False),
                    dict(activation="seen"), dict(answer_ok=False), dict(forbidden=True)]:
            self.assertEqual(summarize([a, {**b, **bad}])["all"]["valid_pairs"], 0)
        self.assertEqual(summarize([{**a, "calls": 0}, b])["all"]["valid_pairs"], 0)

    def test_quality_order_and_unequal_groups(self):
        rows = [run("A"), run("B", activation="not_seen"),
                run("B", 2, usage=dict(input_tokens=100, output_tokens=10, cached_input_tokens=50)),
                run("A", 2), run("A", task="search"), run("B", task="search", quality="fail"),
                run("A", 3), run("B", 3, status="partial"), run("B", 4)]
        result = summarize(rows)
        group = result["all"]
        self.assertEqual((group["pairs"], group["valid_pairs"]), (5, 2))
        self.assertEqual(group["runs"]["B"]["attempted"], 5)
        self.assertEqual(group["runs"]["B"]["passed"], 3)
        self.assertEqual(group["runs"]["B"]["activation"]["not_seen"], 1)
        self.assertEqual(result["tasks"]["search"]["valid_pairs"], 0)
        self.assertEqual(result["orders"]["AB"]["metrics"]["total"]["sum"]["change_pct"], -30)
        self.assertEqual(result["orders"]["BA"]["metrics"]["total"]["sum"]["change_pct"], 10)
        values = group["metrics"]
        self.assertEqual(values["total"]["sum"], {"A": 200, "B": 180, "change_pct": -10})
        self.assertEqual(values["total"]["median"]["B"], 90)
        self.assertEqual(values["total"]["lower"], {"A": 1, "B": 1, "ties": 0})
        self.assertEqual(values["uncached"]["sum"]["A"], 100)
        self.assertEqual(values["duration_ms"]["lower"]["ties"], 2)
        self.assertIsNone(values["calls"]["sum"]["change_pct"])

    def test_missing_counters_and_different_settings(self):
        result = summarize([run("A"), run("B", usage=None), run("A", 2), run("B", 2),
                            run("A", 3), run("B", 3, model="other")])["all"]
        self.assertEqual(result["valid_pairs"], 2)
        self.assertEqual(result["metrics"]["total"]["pairs"], 1)
        self.assertIsNone(result["metrics"]["total"]["sum"])
        self.assertIsNone(result["metrics"]["uncached"]["median"])
        self.assertEqual(result["metrics"]["duration_ms"]["sum"]["A"], 3000)

    def test_contaminated_baseline_or_inconsistent_conditions(self):
        group = summarize([run("A", activation="seen"), run("B"),
                           run("A", 2, mode="auto"), run("B", 2, mode="named"),
                           run("A", 3, gate="strict"), run("B", 3, gate="evidence"),
                           run("A", 4), run("B", 4, activation="not_seen", gate="strict")])["all"]
        self.assertEqual(group["contaminated"], 1)
        self.assertEqual(group["valid_pairs"], 1)
        self.assertEqual(group["metrics"]["total"]["sum"]["A"], 100)

    def test_failed_checks_override_a_pass_label(self):
        for checks in (dict(forbidden=True), dict(changed=True), dict(shell_ok=False), dict(answer_ok=False)):
            with self.subTest(checks=checks):
                group = summarize([run("A"), run("B", **checks)])["all"]
                self.assertEqual(group["runs"]["B"]["passed"], 0)
                self.assertEqual(group["valid_pairs"], 0)
        with self.assertRaises(ValueError):
            summarize([run("A", changed="false")])

    def test_git_evidence_exception_only_for_precommit_under_its_own_gate(self):
        for task, gate, evidence, valid in (("precommit", "strict", True, 0), ("logs", "evidence", True, 0),
                                            ("precommit", "evidence", False, 0), ("precommit", "evidence", True, 1)):
            with self.subTest(task=task, gate=gate, evidence=evidence):
                rows = [run(arm, task=task, gate=gate, shell_ok=False, git_evidence=evidence) for arm in "AB"]
                self.assertEqual(summarize(rows)["all"]["valid_pairs"], valid)
                rows[1]["answer_ok"] = False
                self.assertEqual(summarize(rows)["all"]["valid_pairs"], 0)

    def test_reject_ambiguous_pairs_and_invalid_counters(self):
        for other in (run("A"), run("B", order="BA"), run("B", trial=0), run("B", duration_ms=True),
                      run("B", usage={"input_tokens": 1, "cached_input_tokens": 2})):
            with self.assertRaises(ValueError):
                summarize([run("A"), other])

    @unittest.skipUnless(shutil.which("node"), "Requires Node.js for the offline reader")
    def test_files_open_in_existing_comparator_and_hide_extra_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "rows.json", Path(tmp) / "report"
            src.write_text(json.dumps([run("A"), run("B"), run("A", 2),
                                       run("A", 3, mode="auto"), run("B", 3, mode="named"),
                                       run("A", 4), run("B", 4, forbidden=True)]), encoding="utf-8")
            subprocess.run([sys.executable, "-I", "-B", SCRIPT, src, dst], capture_output=True, check=True)
            with self.assertRaises(FileExistsError):
                export([run("A")], dst)
            for path in dst.iterdir():
                self.assertNotIn("DO_NOT_COPY", path.read_text(encoding="utf-8"))
            result = json.loads(subprocess.check_output(
                ["node", ROOT / "scripts/compare.cjs", dst / "A.json", dst / "B.json"]))
            self.assertEqual(result["pairs"], 4)
            self.assertIn("conditions", result["flags"])
            self.assertIn("quality", result["flags"])
            self.assertEqual(result["matched"], 1)
            self.assertEqual(result["matchedChange"], -30)
            self.assertIn("missing", result["flags"])

    def test_published_trials_are_paired_anonymous_and_match_both_guides(self):
        guide = (ROOT / "docs/benchmark.md").read_text(encoding="utf-8")
        spent = 0
        allowed = {"task", "trial", "order", "arm", "conditions", "mode", "gate", "version",
                   "model", "effort", "duration_ms", "changed", "forbidden", "calls", "usage",
                   "status", "activation", "quality", "shell_ok", "git_evidence", "answer_ok"}
        for series, count, valid in (("auto", 24, 8), ("named", 12, 5), ("recheck", 4, 0), ("selection", 16, 8)):
            rows = json.loads((ROOT / "docs/examples/ab" / (series + ".json")).read_text(encoding="utf-8"))
            self.assertEqual(len(rows), count)
            for i in range(0, count, 2):
                a, b = rows[i:i+2]
                self.assertEqual(a["order"], a["arm"] + b["arm"])
                self.assertEqual((a["task"], a["trial"]), (b["task"], b["trial"]))
                self.assertEqual(a["conditions"], b["conditions"])
            self.assertEqual(sum(r["order"] == "AB" for r in rows), count // 2)
            for row in rows:
                self.assertFalse(row.keys() - allowed)
                self.assertFalse(row.get("changed") or row["forbidden"])
                self.assertRegex(row["conditions"], "^[a-f0-9]{64}$")
                self.assertFalse(row["usage"].keys() - set(module["TOKENS"]))
                spent += row["usage"]["input_tokens"] + row["usage"]["output_tokens"]
            section = summarize(rows)["all"]
            self.assertEqual(section["valid_pairs"], valid)
            if series == "recheck":
                self.assertTrue(all(r["answer_ok"] for r in rows))
            if series == "selection":
                self.assertTrue(all(r["calls"] == 0 for r in rows))
            if not valid:
                self.assertIsNone(section["metrics"]["total"]["sum"])
                continue
            totals = section["metrics"]["total"]["sum"]
            numbers = f'{totals["A"]:,} → {totals["B"]:,}'
            self.assertIn(numbers.replace(",", " "), guide)
            self.assertIn(numbers, guide)
            self.assertIn(f'{totals["change_pct"]:+.2f}%', guide)
        self.assertIn(f"{spent:,}", guide)
        self.assertIn(f"{spent:,}".replace(",", " "), guide)
