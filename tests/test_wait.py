"""Offline Smart Wait checks. Only the dummy CLI calls below use subprocesses."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "wait.py"
W = runpy.run_path(str(SCRIPT))
PRIVATE = "private-workflow-marker"


def workflow(*states, result="success"):
    return dict(databaseId=42, attempt=1, headSha="a"*40, name=PRIVATE, status="completed",
                conclusion=result, jobs=[dict(databaseId=n, name=PRIVATE, status="completed",
                                              conclusion=state) for n, state in enumerate(states, 1)])


def queued():
    run = workflow("success")
    run.update(status="in_progress", conclusion="")
    run["jobs"][0].update(status="queued", conclusion=None)
    return run


class WaitTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.path = self.root / (PRIVATE + ".json")

    def cli(self, expected, code, *args):
        p = subprocess.run([sys.executable, "-I", "-B", SCRIPT, *args], cwd=self.root,
                           input=b"", capture_output=True, timeout=10)
        self.assertEqual(p.stderr, b"")
        self.assertEqual(p.returncode, code)
        self.assertEqual(len(p.stdout.splitlines()), 1)
        self.assertNotIn(PRIVATE.encode(), p.stdout)
        self.assertNotIn(str(self.root).encode(), p.stdout)
        result = json.loads(p.stdout)
        self.assertEqual(result["status"], expected)
        return result

    def snapshot(self, data, expected, code, *args):
        self.path.write_text(json.dumps(data), encoding="utf-8-sig")
        return self.cli(expected, code, "--run-json", self.path.name, *args)

    def test_only_complete_success_passes(self):
        sample = workflow("success", "success")
        self.assertEqual(self.snapshot(sample, "passed", 0, "--expect-jobs", "2")["passed"], 2)
        self.snapshot(sample, "incomplete", 2, "--expect-jobs", "3")
        self.snapshot(workflow(), "incomplete", 2)
        for state in ("unknown", "neutral", "skipped", None, "cancelled"):
            self.assertEqual(W["classify"](workflow("success", state))["status"], "incomplete")
        self.snapshot(queued(), "waiting", 2)
        sample["jobs"][1]["status"] = "queued"
        self.snapshot(sample, "incomplete", 2)
        self.snapshot(workflow("success", result="cancelled"), "incomplete", 2)

    def test_failure_survives_cancellation_and_mismatched_results(self):
        report = self.snapshot(workflow("success", "failure", "cancelled", result="cancelled"),
                               "failed", 1)
        self.assertEqual(report, dict(status="failed", jobs=3, passed=1, failed=1,
                                      cancelled=1, pending=0, unknown=0))
        self.snapshot(workflow("success", "cancelled", result="cancelled"), "incomplete", 2)
        self.snapshot(workflow("timed_out", result="success"), "failed", 1)
        self.snapshot(workflow(result="failure"), "failed", 1)

    def test_red_workflow_without_a_failed_job_does_not_blame_a_test(self):
        data = workflow("success", "success", "cancelled", result="failure")
        result = self.snapshot(data, "failed", 1, "--expect-jobs", "3")
        self.assertEqual(result["evidence"], "only_cancellations_visible")
        self.assertEqual(result["failed"], 0)
        self.assertNotIn("evidence", W["classify"](data, 4))
        data["jobs"][1]["conclusion"] = "failure"
        self.assertNotIn("evidence", W["classify"](data, 3))

    def test_invalid_identity_duplicates_and_oversize(self):
        for key, value in (("databaseId", True), ("headSha", "a"*39), ("attempt", 0),
                           ("jobs", [None]), ("jobs", [{"databaseId": 5}] * 2)):
            sample = workflow("success")
            sample[key] = value
            with self.assertRaises(ValueError):
                W["classify"](sample)
        for data in (b"\xff", b'{"a":0,"a":1}', b"x" * (W["MAX_BYTES"]+1)):
            with self.assertRaises(ValueError):
                W["decode"](data)
        self.path.write_text(PRIVATE, encoding="utf-8")
        self.cli("unavailable", 2, "--run-json", self.path.name)

    def test_marker_and_invalid_arguments(self):
        self.path.touch()
        self.cli("present", 0, "--file", self.path.name)
        for args in (["--file", "../"+self.path.name], ["--file", "."], ["--pid", "0"],
                     ["--pid", "-1"], ["--file", self.path.name, "--timeout", "0"],
                     ["--unknown", PRIVATE], ["--file", self.path.name, "--repo", PRIVATE],
                     ["--github-run", "1"], ["--github-run", "1", "--repo", "../"+PRIVATE]):
            self.cli("unavailable", 2, *args)

    def test_reject_links(self):
        self.path.touch()
        alias = self.root / "alias"
        try:
            alias.symlink_to(self.path)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks not available")
        self.cli("unavailable", 2, "--file", "alias")
        self.cli("unavailable", 2, "--run-json", "alias")

    def test_process_must_be_observed_and_waits_are_bounded(self):
        args = argparse.Namespace(pid=123, file=None, run_json=None, timeout=1, github_run=None)
        with patch.dict(W["wait"].__globals__, running=lambda pid: False):
            self.assertEqual(W["wait"](args)["status"], "not_found")
        states = iter([True, False])
        with patch("time.sleep") as sleep, patch.dict(W["wait"].__globals__, running=lambda pid: next(states)):
            self.assertEqual(W["wait"](args)["status"], "exited")
            sleep.assert_called_once()
        with patch("time.monotonic", side_effect=[10, 10.1, 11]), patch("time.sleep") as sleep:
            with patch.dict(W["wait"].__globals__, running=lambda pid: True):
                self.assertEqual(W["wait"](args)["status"], "timeout")
                self.assertLessEqual(sleep.call_args.args[0], 1)

    def test_online_opt_in_pins_run_revision_and_attempt(self):
        args = argparse.Namespace(run_json=None, file=None, pid=None, timeout=60, github_run=42,
                                  repo="owner/project", expect_jobs=1)
        for key, value in (("headSha", "b"*40), ("attempt", 2), ("databaseId", 43), (None, None)):
            finished = workflow("success")
            if key:
                finished[key] = value
            replies = [subprocess.CompletedProcess([], 0, json.dumps(doc).encode())
                       for doc in (queued(), finished)]
            with (patch("subprocess.run", side_effect=replies) as gh, patch("time.sleep") as sleep,
                  patch.dict(W["wait"].__globals__, github_cli=lambda: "gh")):
                result = W["wait"](args)
                self.assertEqual(result["status"], "changed" if key else "passed")
                sleep.assert_called_once_with(15)
                self.assertEqual(gh.call_count, 2)
                command = gh.call_args.args[0]
                self.assertEqual(command[1:6], ["run", "view", "42", "--repo", "github.com/owner/project"])
                self.assertFalse(gh.call_args.kwargs.get("shell"))
                self.assertLessEqual(gh.call_args.kwargs["timeout"], 30)


if __name__ == "__main__":
    unittest.main()
