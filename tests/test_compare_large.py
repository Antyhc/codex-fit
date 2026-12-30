"""Offline checks for four-way comparisons. Only Git runs as a real subprocess."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import compare_large as compare


def baseline(root, tasks):
    (root / "recipes").mkdir()
    for task in tasks:
        name, _ = compare.bench["skill_source"](task)
        text = f"---\nname: {name}\ndescription: Older {task} description\n---\n\n**How**\n1. Earlier procedure.\n"
        (root / "recipes" / (task + ".en.md")).write_bytes(text.replace("\n", "\r\n").encode())


def command(name, output, code=0):
    return {"type": "command_execution", "command": name, "aggregated_output": output, "exit_code": code}


def event(item):
    return json.dumps({"type": "item.completed", "item": item}).encode() + b"\n"


class CompareLargeTests(unittest.TestCase):
    def test_plan_needs_no_profile_subprocess_or_output_directory(self):
        for args, count in [([], 8), (["--task", "search", "--task", "precommit", "--repeats", "3"], 24)]:
            out = io.StringIO()
            with patch.object(sys, "argv", ["compare_large.py", *args]), redirect_stdout(out), \
                    patch.object(Path, "home", side_effect=AssertionError("Profile access")), \
                    patch.object(Path, "mkdir", side_effect=AssertionError("Directory created")), \
                    patch.object(Path, "write_text", side_effect=AssertionError("File written")), \
                    patch.object(Path, "write_bytes", side_effect=AssertionError("File written")), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("Process launched")):
                compare.main()
            self.assertIn(f"{count} sessions", out.getvalue())
            self.assertIn("Plan only", out.getvalue())
            self.assertIn("--run", out.getvalue())

    def test_each_arm_once_per_task_and_reverse_on_second_pass(self):
        rows = list(compare.schedule(compare.TASKS, 2))
        self.assertEqual(len(rows), len(compare.TASKS) * 8)
        first = set()
        for task in compare.TASKS:
            orders = []
            for trial in (1, 2):
                block = [(order, arm) for t, n, order, arm in rows if (t, n) == (task, trial)]
                order = block[0][0]
                self.assertCountEqual(order, "ABCD")
                self.assertEqual(block, [(order, arm) for arm in order])
                orders.append(order)
            self.assertEqual(orders[0], orders[1][::-1])
            first.add(orders[0])
        self.assertEqual(len(first), len(compare.TASKS))

    def test_baseline_accepts_old_recipe_and_new_skill_layouts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline(root, ["logs"])
            name, arms, helper = compare.materials("logs", root)
            folder = root / "skills" / name
            folder.mkdir(parents=True)
            (root / "recipes/logs.en.md").rename(folder / "SKILL.md")
            self.assertEqual(compare.materials("logs", root), (name, arms, helper))

    def test_only_description_changes_in_c_and_only_d_requests_a_helper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline(root, compare.TASKS)
            for task in compare.TASKS:
                name, arms, helper = compare.materials(task, root)
                self.assertEqual(arms["A"], b"")
                self.assertEqual(arms["D"], compare.bench["skill_source"](task)[1])
                self.assertEqual(helper, (compare.ROOT / "tools" / (task + ".py")).read_bytes())
                before = arms["B"].splitlines(keepends=True)
                self.assertIn(b"Earlier procedure", arms["B"])
                self.assertNotIn(b"\r", arms["B"])
                after = arms["C"].splitlines(keepends=True)
                self.assertNotEqual(before[2], after[2])
                before[2] = arms["D"].splitlines(keepends=True)[2]
                self.assertEqual(before, after)
                requests = [compare.prompt(task, name, arm) for arm in "ABCD"]
                self.assertEqual(requests[:3], [requests[0]] * 3)
                self.assertNotIn("summary.py", requests[0])
                self.assertTrue(requests[3].startswith(requests[0]))
                self.assertIn(f"-I -B .agents/skills/{name}/summary.py", requests[3])

    def test_evidence_requires_a_completed_command_and_expected_output(self):
        key = {"trailing": ["a.cs:2", "b.xml:3"]}
        body = json.dumps(key)
        check = "git diff --cached --check"
        full = "a.cs:2: trailing whitespace.\r\n+one  \r\nb.xml:3: trailing whitespace.\n+two  \n"
        self.assertEqual(compare.observed(event(command(check, full, 2)), key), (False, True))
        self.assertEqual(compare.observed(event(command(check, full.replace("b.xml:3:", "b.xml:30:"), 2)), key),
                         (False, False))
        for cmd, output, code in (("cat file", body, 0), ("python3 summary.py", "{}", 0),
                                  ("python3 summary.py", body, 1)):
            self.assertEqual(compare.observed(event(command(cmd, output, code)), key), (False, False))
        valid = event(command("python3 -I -B summary.py", body))
        self.assertEqual(compare.observed(valid.replace(b"item.completed", b"item.started"), key), (False, False))
        self.assertEqual(compare.observed(b"broken\n" + valid + event(command(check, full, 2)), key), (True, True))

    def test_fake_cli_full_precommit_block_has_fresh_roots_and_no_raw_results(self):
        real_run = subprocess.run
        seen = []
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            baseline(home, ["precommit"])
            cli = str(home / "fake-codex")
            folder = home / "results"
            name, skills, helper = compare.materials("precommit", home)
            answer = {"staged": ["src/Limits.cs", "src/app.xml", "src/client.ts"],
                      "unstaged": ["src/client.ts"], "untracked": ["src/draft.xml"],
                      "trailing": ["src/Limits.cs:2", "src/app.xml:3"], "omitted": 0}

            def dispatch(args, **kw):
                if args[0] == "git":
                    return real_run(args, **kw)
                self.assertEqual(args[0], cli)
                if args[1:] == ["login", "status"]:
                    return subprocess.CompletedProcess(args, 0, b"Logged in using ChatGPT", b"")
                if args[1:] == ["--version"]:
                    return subprocess.CompletedProcess(args, 0, b"codex offline", b"")
                arm = "ABCD"[len(seen)]
                root = kw["cwd"]
                self.assertTrue((root / ".git").is_dir())
                self.assertEqual(kw["input"], compare.prompt("precommit", name, arm).encode())
                seen.append(root)
                skill = root / ".agents" / "skills" / name
                if arm == "A":
                    self.assertFalse(skill.exists())
                else:
                    self.assertEqual((skill / "SKILL.md").read_bytes(), skills[arm])
                if arm == "D":
                    self.assertEqual((skill / "summary.py").read_bytes(), helper)
                else:
                    self.assertFalse((skill / "summary.py").exists())
                result = json.dumps(answer)
                if arm == "D":
                    item = command(f"python3 -I -B .agents/skills/{name}/summary.py", result)
                elif arm == "A":
                    item = command("git diff --cached --check",
                                   "src/Limits.cs:2: trailing whitespace.\n+one  \nsrc/app.xml:3: trailing whitespace.\n+two  \n", 2)
                else:
                    item = command("cat SKILL.md", skills[arm].decode())
                raw = event(item) + event({"type": "agent_message", "text": result})
                raw += b'{"type":"turn.completed","usage":{"input_tokens":120,"output_tokens":30}}\n'
                return subprocess.CompletedProcess(args, 0, raw, b"")

            argv = ["compare_large.py", "--before", str(home), "--run", str(folder), "--codex", cli,
                    "--task", "precommit", "--repeats", "1"]
            with patch.dict(os.environ, {"CODEX_HOME": str(home / ".codex")}), \
                    patch.object(Path, "home", return_value=home), patch.object(sys, "argv", argv), \
                    patch.dict(compare.bench, {"cli_flags": lambda: ["exec", "-s", "read-only"]}), \
                    patch.object(subprocess, "run", side_effect=dispatch), redirect_stdout(io.StringIO()):
                compare.main()
            self.assertEqual(len(set(seen)), 4)
            self.assertFalse(any(path.exists() for path in seen))
            raw = (folder / "rows.json").read_text(encoding="utf-8")
            self.assertFalse((folder / "pending.json").exists())
            for marker in ("Earlier procedure", "src/Limits.cs", "SKILL.md", "summary.py", "fake-codex"):
                self.assertNotIn(marker, raw)
            rows = json.loads(raw)
            self.assertEqual([r["arm"] for r in rows], list("ABCD"))
            self.assertEqual(len({r["conditions"] for r in rows}), 1)
            self.assertTrue(all(r["quality"] == "pass" and not r["changed"] for r in rows))
            self.assertTrue(rows[0]["git_evidence"] and not rows[0]["shell_ok"])
            self.assertEqual([r["arm"] for r in rows if r["helper_ok"]], ["D"])
            self.assertEqual([r["arm"] for r in rows if r["activation"] == "seen"], ["B", "C"])
