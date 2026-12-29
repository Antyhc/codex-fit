"""Negative controls for the optional local catalog check. No Codex required."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import check_recipes as probe


class RecipeScopeTests(unittest.TestCase):
    def test_mismatch_and_cross_project_leaks(self):
        a, b = Path("A"), Path("B")
        name, path = "codex-fit-example", Path(__file__)
        skill = dict(name=name, path=str(path), description="test", enabled=True, scope="repo")
        expected = {a: {name: (path, "repo", "test")}, b: {}}
        for left, right in (([], []), ([skill], [skill]), ([skill, skill], []),
                            ([dict(skill, enabled=False)], []), ([dict(skill, scope="user")], []),
                            ([dict(skill, description="other")], [])):
            data = [dict(cwd="A", skills=left, errors=[]), dict(cwd="B", skills=right, errors=[])]
            with patch.object(probe, "catalog", return_value=data), self.assertRaises(probe.CheckError):
                probe.check(None, (a, b), {}, expected, {"checks": 0})

    def test_only_transient_windows_cleanup_is_retried(self):
        locked = PermissionError()
        locked.winerror = 32
        with patch.object(probe.time, "sleep"), patch.object(probe.shutil, "rmtree") as remove:
            remove.side_effect = [locked, None]
            probe.remove_fixture("fixture")
            self.assertEqual(remove.call_count, 2)
            remove.side_effect = locked
            with self.assertRaises(PermissionError):
                probe.remove_fixture("fixture")
            self.assertEqual(remove.call_count, 8)
            remove.side_effect = PermissionError()
            with self.assertRaises(PermissionError):
                probe.remove_fixture("fixture")
            self.assertEqual(remove.call_count, 9)

    def test_windows_lock_can_outlast_the_old_four_second_window(self):
        locked = PermissionError()
        locked.winerror = 32
        with patch.object(probe.time, "sleep") as pause, patch.object(probe.shutil, "rmtree") as remove:
            remove.side_effect = [locked] * 5 + [None]
            probe.remove_fixture("fixture")
            self.assertEqual(remove.call_count, 6)
            self.assertEqual(pause.call_count, 5)
            elapsed = sum(call.args[0] for call in pause.call_args_list)
            self.assertGreater(elapsed, 4)
            self.assertLessEqual(elapsed, 20)

    def test_windows_probe_rejects_regular_profiles(self):
        env = dict(GITHUB_ACTIONS="true", RUNNER_ENVIRONMENT="github-hosted", RUNNER_OS="Windows")
        with patch.dict(probe.os.environ, env, clear=True):
            with self.assertRaises(probe.CheckError):
                probe.windows_home(False)
            with patch.object(Path, "home", side_effect=RuntimeError), self.assertRaisesRegex(
                    probe.CheckError, "unknown_runner_profile"):
                probe.windows_home(True)
            with patch.object(Path, "home", return_value=Path(__file__).resolve().parent):
                with patch.object(probe.os.path, "lexists", return_value=True), self.assertRaisesRegex(
                        probe.CheckError, "disposable_profile_not_empty"):
                    probe.windows_home(True)
            for key in env:
                with patch.dict(probe.os.environ, {key: ""}), self.assertRaises(probe.CheckError):
                    probe.windows_home(True)
