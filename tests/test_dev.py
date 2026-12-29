"""Offline checks for the Python workflow, trust reporting and output budgets."""
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/dev.py"
FIT = ROOT / "tools/fit.py"
dev = runpy.run_path(str(SCRIPT))
fit = runpy.run_path(str(FIT))


class DevChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "tests").mkdir()
        (self.root / ".git").mkdir()
        self.file = self.root / "app.py"
        self.file.write_bytes(b'raise Exception("never run")\nclass A:\n    @staticmethod\n'
                              b'    async def work():\n        return "private"\n\ndef other(): pass\n')

    def command(self, *args, script=SCRIPT, data=b"", rc=0):
        proc = subprocess.run([sys.executable, "-I", "-B", script, *args], input=data, cwd=self.root,
                              capture_output=True, timeout=30)
        self.assertEqual(proc.returncode, rc, proc.stderr)
        return proc.stdout

    def plan(self, *args):
        return json.loads(self.command("plan", "app.py", *args))

    def test_metadata_only_and_explicit_excerpt(self):
        r = self.plan("--symbol", "A.work")
        self.assertEqual(r["ranges"], [[3, 5]])
        self.assertNotIn("private", str(r))
        self.assertNotIn("untrusted_source", r)
        src = self.plan("--symbol", "A.work", "--code", "--preflight")
        self.assertIn("@staticmethod", src["untrusted_source"][0])
        self.assertNotIn("other", str(src))
        self.assertNotEqual(r["id"], src["id"])

    def test_seen_is_scoped_to_path_content_and_selection(self):
        key = self.plan("--symbol", "A.work", "--code")["id"]
        result = self.plan("--symbol", "A.work", "--code", "--seen", key)
        self.assertEqual(result, dict(file="app.py", id=key, unchanged=True))
        self.assertNotEqual(self.plan("--symbol", "other", "--code")["id"], key)
        (self.root / "second.py").write_bytes(self.file.read_bytes())
        self.assertNotEqual(json.loads(self.command("plan", "second.py", "--symbol", "A.work", "--code"))["id"], key)
        self.file.write_bytes(self.file.read_bytes() + b"# changed")
        self.assertIn("untrusted_source", self.plan("--symbol", "A.work", "--code", "--seen", key))

    def test_selection_rejects_bad_sources(self):
        for name in ("/app.py", "../app.py", ".git/config.py", "a:b.py", "tests", "dir\\app.py"):
            self.assertFalse(self.command("plan", name, rc=2))
        self.assertFalse(self.command("plan", "app.py", "--symbol", "absent", rc=2))
        self.file.write_bytes(b'print(\n')
        self.assertFalse(self.command("plan", "app.py", rc=2))
        self.file.write_bytes(b'x' * (dev["MAX_SOURCE"]+1))
        self.assertFalse(self.command("plan", "app.py", rc=2))

    def test_no_hardlink_read(self):
        os.link(self.file, self.root / "linked.py")
        self.assertFalse(self.command("plan", "linked.py", "--code", rc=2))

    def test_large_block_returns_a_range_only(self):
        self.file.write_bytes(b'def work():\n    return "' + b"x"*6000 + b'"\n')
        r = self.plan("--code")
        self.assertIn("omitted", r)
        self.assertNotIn("untrusted_source", r)
        self.assertEqual(r["ranges"], [[1, 2]])

    def test_select_whole_definitions_in_order(self):
        self.file.write_bytes(b"def a(): pass\ndef b(): pass\ndef c(): pass\ndef lookup(): pass\n")
        focus = self.plan("--task", "lookup")
        self.assertEqual(len(focus["ranges"]), 3)
        self.assertIn([4, 4], focus["ranges"])
        self.assertEqual(focus["ranges"], sorted(focus["ranges"]))

    def test_doctor_and_preview_do_not_import_project(self):
        marker = self.root / "ran"
        (self.root / "tests/test_probe.py").write_text("open('ran','w').close()", encoding="utf-8")
        self.assertTrue(json.loads(self.command("doctor"))["temp_access"])
        self.plan("--preflight")
        self.assertFalse(marker.exists())
        self.assertFalse(self.command("doctor", "--tests", "missing", rc=2))
        self.assertFalse(self.command("check", "--pattern", "../test.py", rc=2))

    def test_actual_failures_keep_exit_code_and_causes(self):
        suite = self.root / "tests/test_probe.py"
        suite.write_text("import unittest\nclass Fail(unittest.TestCase):\n"
                         "    def fail_common(self): raise ValueError('reason')\n" +
                         "".join(f"    def test_{n}(self): self.fail_common()\n" for n in range(14)) +
                         "    def test_other(self): self.fail('distinct')\n", encoding="utf-8")
        out = self.command("check", rc=1)
        self.assertLessEqual(len(out), dev["MAX_REPORT"])
        info = json.loads(out)
        self.assertEqual((info["tests"], info["exit"]), (15, 1))
        self.assertTrue(info["clipped"])
        self.assertEqual(sorted(g["count"] for g in info["groups"]), [1, 14])
        self.assertIn("ValueError: reason", str(info))
        self.assertIn("AssertionError: distinct", str(info))
        self.command("check", "--full", rc=1)
        suite.write_text("import unittest\nclass Pass(unittest.TestCase):\n    def test_ok(self): pass\n",
                         encoding="utf-8")
        self.assertEqual(json.loads(self.command("check", "--pattern", "test_probe.py"))["tests"], 1)

    def test_pipe_keeps_both_ends_and_original_length(self):
        raw = b"="*70 + b"\nFAIL: first\nAssertionError: sample\n" + b"-"*70 + b"\n"
        raw += b"x" * (2 * dev["MAX_READ"]) + b"\nRan 45 tests in 0.1s\nFAILED\n"
        report = dev["compact"](io.BytesIO(raw), 1)
        self.assertEqual(report["bytes"], len(raw))
        self.assertTrue(report["clipped"])
        self.assertEqual(report["groups"][0]["cause"], "AssertionError: sample")
        self.assertEqual(report["tests"], 45)
        self.assertIn("FAILED", report["tail"])

    def test_output_limits_and_binary_data(self):
        for data in (b"\x00"*1200, b"\xff"*5000, b"a"*(dev["MAX_READ"]+1)):
            info = dev["compact"](io.BytesIO(data), 7)
            self.assertEqual(info["exit"], 7)
            self.assertTrue(info["clipped"])
            self.assertLessEqual(len(json.dumps(info, ensure_ascii=False).encode())+1, dev["MAX_REPORT"])

    def test_dev_hook_keeps_code_and_user_text_out_of_developer_context(self):
        def event(prompt):
            obj = dict(prompt=prompt, hook_event_name="UserPromptSubmit", cwd=str(self.root))
            return json.loads(self.command("hook", fit["scope"](self.root), fit["fingerprint"](),
                                           script=FIT, data=json.dumps(obj).encode()))
        value = event("fit ru dev app.py A.work\nKeep this question private")
        guide = value["hookSpecificOutput"]["additionalContext"]
        self.assertIn("3-5", guide)
        for marker in ("app.py", "A.work", "private", "вопрос", "без команд"):
            self.assertNotIn(marker, guide)
        for bad in ("fit dev ../app.py", "fit dev app.py X.work", "fit dev app.py | cmd", "fit dev app.txt"):
            self.assertEqual(event(bad)["decision"], "block")
        self.assertFalse(self.command("ask", "fit dev app.py", script=FIT, rc=2))

    def test_inventory_never_assumes_enabled_means_trusted(self):
        path = self.root / ".codex/hooks.json"
        h = dict(source="project", eventName="userPromptSubmit", sourcePath=str(path),
                 enabled=True, trustStatus="untrusted")
        data = {"data": [dict(cwd=str(self.root), hooks=[h])]}
        for state in ("untrusted", "trusted", "modified"):
            h["trustStatus"] = state
            self.assertEqual(fit["inventory"](data, self.root), state)
        h.update(trustStatus="trusted", enabled=False)
        self.assertEqual(fit["inventory"](data, self.root), "disabled")
        h.update(enabled=True, source="user")
        self.assertEqual(fit["inventory"](data, self.root), "unknown")
        h.update(source="project", sourcePath=str(path.parent / "other.json"))
        self.assertEqual(fit["inventory"](data, self.root), "unknown")


class DevelopmentReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        report = runpy.run_path(str(ROOT / "scripts/dev_report.py"))
        cls.rows = json.loads(report["DATA"].read_bytes())
        cls.compare = staticmethod(report["compare"])

    def test_published_counts_and_quality(self):
        results = self.compare(self.rows)
        for key, pairs, total_a, total_b, checks in (
            ("plan/all", 8, 823951, 837700, 50), ("failures/all", 2, 196553, 223254, 12)
        ):
            s = results[key]
            self.assertEqual((s["pairs"], s["both_passed"]), (pairs, pairs))
            self.assertEqual((s["A"]["total"], s["B"]["total"]), (total_a, total_b))
            self.assertEqual((s["A"]["hidden"], s["B"]["hidden"]), (checks, checks))
        self.assertEqual(results["plan/all"]["B"]["used_check"], 0)
        self.assertEqual(results["failures/all"]["B"]["used_check"], 2)

    def test_bad_evidence_is_never_silently_discarded(self):
        first, *rest = self.rows
        for bad in (rest, [first] + self.rows, [dict(first, cached=first["input"] + 1)] + rest,
                    [dict(first, snapshot="0" * 64)] + rest):
            with self.assertRaises(ValueError):
                self.compare(bad)
        failed = self.compare([{**first, "pass": False}] + rest)
        self.assertEqual(failed["plan/all"]["both_passed"], 7)
        self.assertEqual(failed["plan/all"]["pairs"], 8)
