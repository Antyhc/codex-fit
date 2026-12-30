"""Desktop tests without a display. The optional --smoke exercises real Tk rendering."""
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import Mock, patch

D = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools" / "desktop.py"))
Row = D["Row"]
PRIVATE = "private-example-only"
CLEAN = Row(0, 6, 125, 70, 2, None, 0, 0, 0)
FAIL = Row(0, 3, 125, 70, 2, None, 0, 0, 1)


class DesktopTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.output = self.root / "history.json"

    @unittest.skipUnless(shutil.which("node"), "Node required for Doctor")
    def test_demo_and_local_export_only_keep_numbers(self):
        self.assertEqual(D["example"](), Row(0, 0, 1290, 800, 3, None, 2, 0, 0))
        file = self.root / (PRIVATE + " данные.jsonl")
        events = [dict(type="thread.started", thread_id=PRIVATE), dict(type="turn.started"),
                  dict(type="item.completed", item=dict(id="1", type="command_execution",
                       command=PRIVATE, aggregated_output=PRIVATE, exit_code=1, status="failed")),
                  dict(type="turn.completed", usage=dict(input_tokens=20, output_tokens=5))]
        file.write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
        row = D["analyze"](file)
        self.assertEqual(row.failures, 1)
        self.assertEqual(row.total, 25)
        D["save"](self.output, [row])
        raw = self.output.read_text()
        self.assertNotIn(PRIVATE, raw)
        self.assertNotIn('"', raw)
        self.assertEqual(D["load"](self.output), [row])

    def test_history_schema_bounds_and_no_overwrite(self):
        D["save"](self.output, [CLEAN, FAIL])
        with self.assertRaises(FileExistsError):
            D["save"](self.output, [FAIL])
        self.assertEqual(D["load"](self.output), [CLEAN, FAIL])
        for doc in ([1, []], [1, [CLEAN]*101], [2, [CLEAN]], [True, [CLEAN]],
                    [1, [CLEAN._replace(state=3)]], [1, [CLEAN._replace(tip=42)]],
                    [1, [CLEAN._replace(reads=PRIVATE)]], [1, [CLEAN._replace(failures=True)]],
                    [1, [CLEAN._replace(calls=-1)]], [1, [CLEAN._replace(cached=150)]],
                    [1, [CLEAN._replace(large=3)]], [1, [[*CLEAN, PRIVATE]]]):
            self.output.write_text(json.dumps(doc))
            with self.assertRaises(ValueError):
                D["load"](self.output)
        self.output.write_bytes(b" "*32769)
        with self.assertRaises(ValueError):
            D["load"](self.output)

    def test_watch_notifies_only_on_new_evidence(self):
        failed = Row(2, 3, None, None, None, None, None, None, None)
        self.assertTrue(D["new_failure"](CLEAN, FAIL))
        self.assertTrue(D["new_failure"](FAIL, FAIL._replace(failures=2)))
        self.assertFalse(D["new_failure"](FAIL, FAIL))
        self.assertTrue(D["new_failure"](CLEAN, failed))
        self.assertFalse(D["new_failure"](failed, failed))

    def test_watch_stop_and_unchanged_files_do_not_invoke_node(self):
        window = D["Window"].__new__(D["Window"])
        window.root = Mock()
        window.root.after.return_value = "callback"
        window.draw = Mock()
        window.timer = None
        self.output.touch()
        window.path = self.output
        window.last = D["stamp"](self.output)
        with patch("subprocess.run") as run:
            window.watch()
            window.poll()
            window.watch()
            self.assertIsNone(window.timer)
            window.root.after_cancel.assert_called_once_with("callback")
            run.assert_not_called()

    def test_changed_failure_does_not_duplicate_notifications(self):
        window = D["Window"].__new__(D["Window"])
        window.root, window.rows, window.draw = Mock(), [CLEAN], Mock()
        window.path, window.last, window.row = self.output, None, CLEAN
        window.baseline = CLEAN
        self.output.touch()
        with patch.dict(D["Window"].read.__globals__, analyze=lambda p: FAIL):
            window.read()
            self.output.write_bytes(b"changed")
            window.read()
            window.root.bell.assert_called_once()
            self.assertEqual(window.row, FAIL)

    def test_incomplete_turn_does_not_repeat_an_old_alert(self):
        window = D["Window"].__new__(D["Window"])
        window.root, window.rows, window.draw = Mock(), [], Mock()
        window.timer = None
        window.reset()
        window.path = self.output
        partial = Row(1, 4, None, None, None, None, None, None, None)
        for n, reading in enumerate([FAIL, partial, FAIL, partial, FAIL._replace(failures=2)]):
            self.output.write_bytes(b"x" * (n + 1))
            with patch.dict(D["Window"].read.__globals__, analyze=lambda p: reading):
                window.read()
            self.assertEqual(window.row, reading)
            self.assertEqual(window.root.bell.call_count, int(n == 4))
        self.assertEqual(len(window.rows), 3)
        window.reset()
        self.assertIsNone(window.baseline)

    def test_unavailable_node_and_invalid_input(self):
        self.output.touch()
        with patch("shutil.which", return_value=None), self.assertRaises(ValueError):
            D["analyze"](self.output)
        with self.assertRaises(ValueError):
            D["stamp"](self.root)
        with self.output.open("wb") as stream:
            stream.truncate(16*1024*1024 + 1)
        with patch("subprocess.run") as run, self.assertRaises(ValueError):
            D["analyze"](self.output)
        run.assert_not_called()

    def test_failure_does_not_leave_stale_state_or_watch(self):
        window = D["Window"].__new__(D["Window"])
        window.root = Mock()
        window.draw = Mock()
        window.timer, window.path, window.last, window.row = "timer", self.output, None, CLEAN
        window.read()
        window.root.after_cancel.assert_called_once_with("timer")
        self.assertIsNone(window.path)
        self.assertIsNone(window.row)
        self.assertEqual(window.notice, "error")


if __name__ == "__main__":
    unittest.main()
