"""Offline cross-checks for the synthetic projects used in live comparisons."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.benchmark import git, project
from scripts.large_fixtures import make


class LargeFixtureTests(unittest.TestCase):
    def test_refuses_unknown_tasks_and_existing_files_before_init(self):
        with project() as root:
            with self.assertRaises(ValueError):
                make(root, "other", git)
            self.assertFalse(any(root.iterdir()))
            (root / "app.jsonl").write_bytes(b"keep")
            with self.assertRaises(ValueError):
                make(root, "logs", git)
            self.assertFalse((root / ".git").exists())
            self.assertEqual((root / "app.jsonl").read_bytes(), b"keep")

    def test_million_lines_include_decoys_and_malformed_records(self):
        with project() as root:
            expected = make(root, "logs", git)
            codes = {}
            noise = invalid = total = 0
            with (root / "app.jsonl").open("rb") as stream:
                for n, line in enumerate(stream, 1):
                    # Parse each candidate once. Ordinary lines use one known, valid record.
                    if line == b'{"level":"INFO","code":"OK"}\n':
                        continue
                    try:
                        item = json.loads(line.decode("utf-8"))
                    except json.JSONDecodeError:
                        invalid += 1
                        continue
                    if item["level"] == "ERROR":
                        total += 1
                        codes.setdefault(item["code"], []).append(n)
                    elif "ERROR" in item.get("message", ""):
                        noise += 1
            self.assertEqual(n, 1_000_000)
            self.assertGreater(noise, total)
            self.assertEqual((total, invalid, len(codes)), (13, 3, 3))
            self.assertEqual(expected, {"errors": total, "invalid": invalid, "omitted": 0,
                                         "codes": {code: {"count": len(hits), "lines": hits[:3]}
                                                   for code, hits in codes.items()}})

    def test_search_counts_matching_lines_once_in_tracked_sources(self):
        with project() as root:
            expected = make(root, "search", git)
            self.assertEqual(len(git(root, "ls-files", "src/").splitlines()), 600)
            lines = git(root, "grep", "-n", "-F", "-e", "retry.limit", "--", "src/").decode().splitlines()
            first = {}
            for line in lines:
                path, n, _ = line.split(":", 2)
                first.setdefault(path, int(n))
            self.assertEqual((len(lines), len(first)), (200, 4))
            self.assertEqual({Path(p).suffix for p in first}, {".cs", ".ts", ".xml"})
            self.assertIn("retry.limit", (root / "src/local.ts").read_text())
            self.assertIn("retry.limit", git(root, "show", ":notes.md").decode())
            self.assertTrue(any(line.count("retry.limit") > 1 for line in lines))
            self.assertEqual(expected, {"matching_lines": len(lines), "first": first, "omitted": 0})

    def test_precommit_includes_partial_staging_but_excludes_installed_skill(self):
        with project() as root:
            expected = make(root, "precommit", git)
            skill = root / ".agents/skills/codex-fit-precommit/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_bytes(b"fixture")
            self.assertEqual(git(root, "check-ignore", str(skill.relative_to(root).as_posix())).strip(),
                             b".agents/skills/codex-fit-precommit/SKILL.md")
            staged = git(root, "diff", "--cached", "--name-only").decode().splitlines()
            unstaged = git(root, "diff", "--name-only").decode().splitlines()
            untracked = git(root, "ls-files", "--others", "--exclude-standard").decode().splitlines()
            self.assertEqual(set(staged) & set(unstaged), {"src/client.ts"})
            self.assertEqual(untracked, ["src/draft.xml"])
            with self.assertRaises(subprocess.CalledProcessError) as err:
                git(root, "diff", "--cached", "--check")
            self.assertEqual(err.exception.returncode, 2)
            diagnostics = [line.rsplit(": ", 1)[0] for line in err.exception.stdout.decode().splitlines()
                           if line.startswith("src/")]
            self.assertEqual(len(diagnostics), 2)
            self.assertEqual(expected, {"staged": staged, "unstaged": unstaged, "untracked": untracked,
                                        "trailing": diagnostics, "omitted": 0})
