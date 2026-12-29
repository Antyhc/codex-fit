"""Offline checks for the three standalone helpers. Git and file reads are real."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BENCH = runpy.run_path(str(ROOT / "scripts" / "benchmark.py"))
git = BENCH["git"]
PRIVATE = "private-fixture-marker"


class HelperTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.project = self.root / "проект с пробелами"
        self.project.mkdir()
        self.secret = self.root / "outside"
        self.secret.write_text(PRIVATE, encoding="utf-8")

    def initialize(self):
        git(self.project, "init", "-q", "--template=")

    def invoke(self, name, *args, fail=False, extra_env=None):
        # Also exercise a copied summary.py with no package or neighboring modules.
        helper = self.root / "summary.py"
        helper.write_bytes((ROOT / "tools" / (name + ".py")).read_bytes())
        proc = subprocess.run(
            [sys.executable, "-I", "-B", helper, *args], cwd=self.project, input=PRIVATE.encode(),
            capture_output=True, timeout=20, env={**os.environ, **(extra_env or {})})
        for marker in (PRIVATE, str(self.root), "Traceback"):
            self.assertNotIn(marker.encode(), proc.stdout + proc.stderr)
        if fail:
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertTrue(proc.stderr)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, b"")
        self.assertEqual(len(proc.stdout.splitlines()), 1)
        return json.loads(proc.stdout)

    def link(self, path, target):
        try:
            path.symlink_to(target, target_is_directory=target.is_dir())
        except (OSError, NotImplementedError):
            self.skipTest("Local system cannot create symlinks")

    def test_published_tasks_and_unchanged_files(self):
        for task, args in [("logs", ["app.jsonl"]), ("search", ["retry.limit", "src"]), ("precommit", [])]:
            with self.subTest(task=task):
                self.project = self.root / task
                self.project.mkdir()
                expected = BENCH["fixture"](self.project, task)
                before = BENCH["digest"](self.project)
                index = self.project / ".git/index"
                snapshot = index.read_bytes() if index.exists() else None
                poison = dict(GIT_DIR=str(self.root / "unused"), GIT_INDEX_FILE=str(self.secret))
                self.assertEqual(self.invoke(task, *args, extra_env=poison), dict(expected, omitted=0))
                self.assertEqual(BENCH["digest"](self.project), before)
                self.assertEqual(index.read_bytes() if index.exists() else None, snapshot)
                self.assertEqual(self.secret.read_text(encoding="utf-8"), PRIVATE)

    def test_missing_arguments_non_git_input_and_no_stdin(self):
        for task, args in (("logs", []), ("logs", ["-"]), ("search", []), ("search", [PRIVATE, "."]),
                           ("precommit", []), ("precommit", [PRIVATE])):
            with self.subTest(task=task, args=args):
                self.invoke(task, *args, fail=True)

    def test_logs_keep_physical_lines_counts_and_bounded_output(self):
        def row(code, level="ERROR"):
            return json.dumps(dict(level=level, code=code, message=PRIVATE), ensure_ascii=False).encode()
        lines = [row("info", "INFO"), row("Ж"), row("a"), b"{", row("a"), row("a"), row("a"),
                 row("b"), row(404), row("d"), row("c"), row("e"), b"\xff", b"[]", b"", b"NaN",
                 row(None), row("a b"), row(""), row("x" * 65), row("ignored", "error")]
        (self.project / "лог.jsonl").write_bytes(b"\xef\xbb\xbf" + b"\r\n".join(lines))
        data = self.invoke("logs", "лог.jsonl")
        self.assertEqual(data, dict(errors=10, invalid=9, omitted=2, codes={
            "a": dict(count=4, lines=[3, 5, 6]), "404": dict(count=1, lines=[9]),
            "b": dict(count=1, lines=[8]), "c": dict(count=1, lines=[11]),
            "d": dict(count=1, lines=[10])}))

    def test_empty_files_and_empty_worktree(self):
        self.initialize()
        (self.project / "empty").touch()
        self.assertEqual(self.invoke("logs", "empty"), dict(errors=0, codes={}, invalid=0, omitted=0))
        git(self.project, "add", "empty")
        self.assertEqual(self.invoke("search", "missing", "."), dict(matching_lines=0, first={}, omitted=0))
        self.assertEqual(self.invoke("precommit"), dict(staged=["empty"], unstaged=[], untracked=[],
                                                      trailing=[], omitted=0))

    def test_search_tracked_working_text_binary_exclusions_and_results_limit(self):
        self.initialize()
        src = self.project / "src"
        src.mkdir()
        names = [f"src/{part}.ts" for part in ("Z", "Q", "АБ", "d", "a", "foo bar", "-b")]
        for name in names:
            (self.project / name).write_bytes(b"first line\n")
        (src / "data.bin").write_bytes(b"retry.limit\n\0")
        (src / "broken.xml").write_bytes(b"retry.limit\n\xff")
        (src / "removed").write_bytes(b"retry.limit\n")
        (self.project / "other").write_bytes(b"retry.limit")
        git(self.project, "add", ".")
        (src / "removed").unlink()
        (src / "local.cs").write_bytes(b"retry.limit")
        for name in names:
            with (self.project / name).open("a", encoding="utf-8") as file:
                file.write("retry_limit\nRetry.limit\nretry.limit retry.limit\n" + PRIVATE + " retry.limit\n")
        expected = dict(matching_lines=14, first={name: 4 for name in sorted(names)[:5]}, omitted=2)
        self.assertEqual(self.invoke("search", "retry.limit", "src"), expected)
        self.assertEqual(self.invoke("search", "-n", "src")["matching_lines"], 0)

    def test_precommit_diff_additions_hunks_partial_staging_and_untracked_limit(self):
        self.initialize()
        target = self.project / "Ключ файла.cs"
        original = [str(n) + "\n" for n in range(1, 21)]
        original[1] = "untouched  \n"
        target.write_bytes("".join(original).encode())
        git(self.project, "add", ".")
        git(self.project, "-c", "user.name=Test", "-c", "user.email=t@example.invalid",
            "-c", "commit.gpgSign=false", "commit", "-qm", "test")
        original[3] = "++ " + PRIVATE + " \n"
        original[14] = "\tchange\t\n"
        target.write_bytes("".join(original).encode())
        (self.project / "a.bin").write_bytes(b"\x00secret  \n")
        (self.project / "z.ts").write_bytes(b"one\nlast  ")
        git(self.project, "add", ".")
        target.write_bytes(b"left out\n")
        names = [f"file-{i}.txt" for i in range(12)]
        for name in names:
            (self.project / name).touch()
        data = self.invoke("precommit")
        self.assertEqual(data, dict(staged=["a.bin", "z.ts", target.name], unstaged=[target.name],
                                    untracked=sorted(names)[:10], omitted=2,
                                    trailing=sorted(["z.ts:2", target.name + ":4", target.name + ":15"])))

    def test_precommit_limits_are_independent(self):
        self.initialize()
        for i in range(11):
            (self.project / f"item-{i}.py").write_bytes(b"trailing  \n")
        git(self.project, "add", ".")
        for p in self.project.glob("*.py"):
            p.write_bytes(b"later\n")
        data = self.invoke("precommit")
        self.assertEqual(data["omitted"], 3)
        for key in ("staged", "unstaged", "trailing"):
            self.assertEqual(len(data[key]), 10)

    def test_configured_local_filters_refused(self):
        self.initialize()
        git(self.project, "config", "--local", "filter.test.clean", PRIVATE)
        self.invoke("precommit", fail=True)

    def test_parent_absolute_and_linked_paths_refused(self):
        self.initialize()
        for name in ("../outside", str(self.secret), "."):
            self.invoke("logs", name, fail=True)
        for folder in ("..", str(self.project), "missing"):
            self.invoke("search", "key", folder, fail=True)
        if hasattr(os, "link"):
            os.link(self.secret, self.project / "hardlink")
            self.invoke("logs", "hardlink", fail=True)

    def test_tracked_file_replaced_with_link(self):
        self.initialize()
        path = self.project / "file"
        path.touch()
        git(self.project, "add", ".")
        path.unlink()
        self.link(path, self.secret)
        self.invoke("search", PRIVATE, ".", fail=True)
        self.invoke("logs", "file", fail=True)

    def test_linked_directory_and_repository_refused(self):
        self.initialize()
        self.link(self.project / "linked", self.root)
        self.invoke("logs", "linked/outside", fail=True)
        self.invoke("search", PRIVATE, "linked", fail=True)
        other = self.root / "other"
        other.mkdir()
        self.link(other / ".git", self.project / ".git")
        self.project = other
        self.invoke("precommit", fail=True)
        self.invoke("search", PRIVATE, ".", fail=True)
