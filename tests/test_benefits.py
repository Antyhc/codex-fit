"""Reproduce the documented payloads with synthetic inputs and real Git."""
import json
import os
import runpy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BenefitsTests(unittest.TestCase):
    def test_examples_are_isolated_and_match_the_tables(self):
        with tempfile.TemporaryDirectory() as folder:
            # Even in a Git hook, the example must not touch the caller's index.
            env = dict(os.environ, GIT_INDEX_FILE=str(Path(folder).resolve() / "caller-index"),
                       GIT_DIR=str(Path(folder).resolve() / "caller-repo"), GIT_DEFAULT_HASH="sha256")
            result = subprocess.run([sys.executable, "-I", "-B", ROOT / "docs/examples/benefits.py"],
                                    cwd=folder, env=env, capture_output=True, check=True, timeout=60)
            self.assertEqual(list(Path(folder).iterdir()), [])
        data = json.loads(result.stdout)
        self.assertEqual(set(data), {"logs", "search", "precommit", "diff", "failed", "report"})
        docs = (ROOT / "docs/benefits.md").read_text(encoding="utf-8")
        for key, expected in {
            "logs": ("3 errors", "E_IO x2 at 1, 5000", "E_Карта x1 at 10000"),
            "search": ("102 matches", "src/retry.py:1-2", "tests/test_retry.py:4-103"),
            "precommit": ("Staged src/retry.py and tests/test_retry.py", "Untracked notes.txt",
                          "Trailing space at tests/test_retry.py:42", "Secrets not checked"),
            "diff": ("src/retry.py:2", "from 5 to 10", "44 assertions", "6-49", "Tests not run"),
            "failed": ("100 tests", "90 passed, 2 skipped", "6 errors", "missing rates.csv",
                       "2 failures", "expected 3, got 5", "Check fixtures first"),
            "report": ("3/5", "Missed src/cart.py:22, src/cart.py:24", "No data for src/rules.py:8"),
        }.items():
            with self.subTest(key=key):
                row = data[key]
                self.assertNotIn("text", row)
                summary = row["summary"]
                for term in expected:
                    self.assertIn(term, summary)
                full, brief = row["full_bytes"], row["summary_bytes"]
                self.assertEqual(len((summary + "\n").encode()), brief)
                self.assertLess(brief, full)
                self.assertEqual(row["reduction_pct"], round(100 * (1 - brief / full), 3))
                for separator in (",", " "):
                    number = f"{full:,}".replace(",", separator)
                    self.assertIn(f"| {number} | {brief} |", docs)

    def test_exact_tokenizer_inputs_without_a_tokenizer_dependency(self):
        # If either text changes, rerun the documented o200k_base command.
        import hashlib
        fixtures = {
            "logs": (139006, 35, "856f17675c5901010517b8b3b9aa74a132109c0a2de00d1eeebe20cb0748f713"),
            "search": (2033, 30, "7fc198ac56421d7c5c2e4071d49d7763416df7e5e61c110788e1f4fe85d854d7"),
            "precommit": (1563, 32, "d704cac11ca9eaa63f337bdbb8efa52c907d28db9e029d8ac02d026dca160704"),
            "diff": (1416, 37, "0ad4ea1a4ff67bd59bb6694d5fe72b36012127d5e2e33079291abef7308aec33"),
            "failed": (1387, 48, "d06c20ddc7e8f20033265e58fc9b1382e556f7145a02f301ab12229a99fb4afc"),
            "report": (830, 32, "b2d004d24854c6b84cf99acd223952a1df5013aff1e182ab89e5d8883ade2ffc"),
        }
        raw = subprocess.check_output([sys.executable, "-I", "-B", ROOT / "docs/examples/benefits.py",
                                       "--include-text"], timeout=60)
        self.assertNotIn(b"\r", raw)
        docs = (ROOT / "docs/benefits.md").read_text(encoding="utf-8")
        data = json.loads(raw)
        self.assertEqual(set(data), set(fixtures))
        for key, (full, brief, digest) in fixtures.items():
            row = data[key]
            self.assertNotIn("\r", row["text"])
            self.assertTrue(row["text"].endswith("\n"))
            self.assertEqual(len(row["text"].encode()), row["full_bytes"])
            pair = row["text"] + "\0" + row["summary"] + "\n"
            self.assertEqual(hashlib.sha256(pair.encode()).hexdigest(), digest)
            for separator in (",", " "):
                self.assertIn(f"| {full:,} → {brief} |".replace(",", separator), docs)

    def test_pr_summary_rejects_a_mismatched_expectation(self):
        module = runpy.run_path(str(ROOT / "docs/examples/benefits.py"))
        with tempfile.TemporaryDirectory() as folder:
            patch = module["git_examples"](Path(folder).resolve(), True)["diff"]["text"]
        self.assertIn("+    assert clamp(retry_limit=6) == 6", patch)
        bad = patch.replace("clamp(retry_limit=6) == 6", "clamp(retry_limit=6) == 7")
        with self.assertRaisesRegex(ValueError, "changed assertions"):
            module["describe_patch"](bad.encode())
