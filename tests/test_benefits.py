"""Reproduce the documented payloads with synthetic inputs and real Git."""
import json
import os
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
            result = subprocess.run([sys.executable, "-I", "-B", ROOT / "examples/benefits.py"],
                                    cwd=folder, env=env, capture_output=True, check=True, timeout=60)
            self.assertEqual(list(Path(folder).iterdir()), [])
        data = json.loads(result.stdout)
        self.assertEqual(set(data), {"logs", "search", "precommit"})
        docs = (ROOT / "docs/benefits.md").read_text(encoding="utf-8")
        for key, expected in {
            "logs": ("3 errors", "E_IO x2 at 1, 5000", "E_Карта x1 at 10000"),
            "search": ("102 matches", "src/retry.py:1-2", "tests/test_retry.py:4-103"),
            "precommit": ("Staged src/retry.py and tests/test_retry.py", "Untracked notes.txt",
                          "Trailing space at tests/test_retry.py:42", "Secrets not checked")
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
        }
        raw = subprocess.check_output([sys.executable, "-I", "-B", ROOT / "examples/benefits.py",
                                       "--include-text"], timeout=60)
        self.assertNotIn(b"\r", raw)
        docs = (ROOT / "docs/benefits.md").read_text(encoding="utf-8")
        data = json.loads(raw)
        for key, (full, brief, digest) in fixtures.items():
            row = data[key]
            self.assertNotIn("\r", row["text"])
            self.assertTrue(row["text"].endswith("\n"))
            self.assertEqual(len(row["text"].encode()), row["full_bytes"])
            pair = row["text"] + "\0" + row["summary"] + "\n"
            self.assertEqual(hashlib.sha256(pair.encode()).hexdigest(), digest)
            for separator in (",", " "):
                self.assertIn(f"| {full:,} → {brief} |".replace(",", separator), docs)
