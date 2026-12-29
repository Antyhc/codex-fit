"""Offline checks for the paired experiment. Git is real. Codex is never launched."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import benchmark as bench


def events(*items, usage=None):
    rows = [{"type": "item.completed", "item": item} for item in items]
    rows.append({"type": "turn.completed", "usage": usage})
    return b"".join(json.dumps(row).encode() + b"\n" for row in rows)


class BenchmarkTests(unittest.TestCase):
    def test_default_and_custom_plans_never_start_processes_or_touch_a_profile(self):
        for args, count in (([], 2), (["--task", "search", "--task", "precommit", "--pairs", "4"], 16)):
            out = io.StringIO()
            with patch.object(sys, "argv", ["benchmark.py", *args]), redirect_stdout(out), \
                    patch.object(Path, "home", side_effect=AssertionError("Profile access")), \
                    patch.object(Path, "mkdir", side_effect=AssertionError("Directory created")), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("Command started")):
                bench.main()
            self.assertIn(f"{count} sessions", out.getvalue())
            self.assertIn("Plan only", out.getvalue())
            self.assertIn("--run", out.getvalue())

    def test_balanced_pairs_and_complementary_task_order(self):
        tasks = ("logs", "search", "precommit")
        rows = list(bench.schedule(tasks, 4))
        self.assertEqual(len(rows), 24)
        for task in tasks:
            orders = []
            for n in range(1, 5):
                pair = [(order, arm) for t, i, order, arm in rows if (t, i) == (task, n)]
                order = pair[0][0]
                self.assertEqual(pair, [(order, arm) for arm in order])
                orders.append(order)
            self.assertCountEqual(orders, ["AB", "BA"] * 2)
        self.assertNotEqual(rows[0][2], rows[2][2])

    def test_fixtures_match_real_git_and_physical_lines(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            caller = root / "caller-index"
            with patch.dict(os.environ, GIT_INDEX_FILE=str(caller), GIT_DIR=str(root / "caller-repo")):
                logs, search, pre = (root / task for task in ("logs", "search", "precommit"))
                for project in (logs, search, pre):
                    project.mkdir()
                answer = bench.fixture(logs, "logs")
                self.assertTrue((logs / ".git").is_dir())
                hits, invalid = {}, []
                for i, line in enumerate((logs / "app.jsonl").read_bytes().splitlines(), 1):
                    try:
                        entry = json.loads(line)
                    except ValueError:
                        invalid.append(i)
                        continue
                    if entry["level"] == "ERROR":
                        hits.setdefault(entry["code"], []).append(i)
                self.assertEqual(invalid, [1252])
                codes = {k: {"count": len(v), "lines": v[:3]} for k, v in hits.items()}
                self.assertEqual(answer, {"errors": sum(map(len, hits.values())), "invalid": 1, "codes": codes})
                self.assertGreater(len(hits["E_OPEN"]), 3)

                answer = bench.fixture(search, "search")
                matches = bench.git(search, "grep", "-n", "-F", "retry.limit", "--", "src/").decode().splitlines()
                first = {}
                for line in matches:
                    file, number, _ = line.split(":", 2)
                    first.setdefault(file, int(number))
                self.assertEqual(answer, {"matching_lines": len(matches), "first": first})
                self.assertNotIn("src/local.py", first)
                self.assertTrue((search / "src/local.py").exists())

                answer = bench.fixture(pre, "precommit")
                def files(*args):
                    return bench.git(pre, *args).decode().splitlines()

                self.assertEqual(answer["staged"], files("diff", "--cached", "--name-only"))
                self.assertEqual(answer["unstaged"], files("diff", "--name-only"))
                self.assertEqual(answer["untracked"], files("ls-files", "--others", "--exclude-standard"))
                trailing = [f"{file}:{i}" for file in answer["staged"]
                            for i, line in enumerate(bench.git(pre, "show", ":" + file).splitlines(), 1)
                            if line.endswith(b" ")]
                self.assertEqual(answer["trailing"], trailing)
                for project in (logs, pre):
                    copy = root / (project.name + "-copy")
                    copy.mkdir()
                    bench.fixture(copy, project.name)
                    self.assertEqual(bench.digest(project), bench.digest(copy))
                self.assertFalse(caller.exists())
                self.assertFalse((root / "caller-repo").exists())

    def test_wrong_or_ambiguous_answers_fail(self):
        expected = {"errors": 1, "codes": {"X": {"count": 1, "lines": [3]}}}
        valid = json.dumps(expected)
        self.assertTrue(bench.grade(valid, expected))
        for bad in (valid.replace('"count": 1', '"count": 0, "count": 1'),
                    valid.replace("[3]", "[4]"), valid.replace("1", "true"),
                    valid.replace("1", '"1"'), valid.replace("1", "1.0"),
                    valid[:-1] + ', "extra": 0}', "Here is the result " + valid, "{}", "[]"):
            self.assertFalse(bench.grade(bad, expected), bad)
        self.assertTrue(bench.grade('{"staged":["b","a"]}', {"staged": ["a", "b"]}))
        self.assertFalse(bench.grade('{"staged":["a","a"]}', {"staged": ["a", "b"]}))

    def test_read_evidence_requires_the_right_skill_and_successful_command(self):
        name, body = bench.skill_source("logs")
        _, other = bench.skill_source("search")
        expected = {"errors": 7}
        answer = dict(type="agent_message", text=json.dumps(expected))
        counters = dict(input_tokens=1024, output_tokens=58, cached_input_tokens=256, reasoning_output_tokens=23)
        for content, rc, active in ((body.decode(), 0, "seen"), (name, 0, "not_seen"),
                                    (other.decode(), 0, "not_seen"), (body.decode(), 1, "not_seen")):
            item = dict(type="command_execution", command=f"cat .agents/skills/{name}/SKILL.md",
                        aggregated_output=content, exit_code=rc)
            raw = events(item, answer, usage={**counters, "private": "fixture-marker"})
            row = bench.assess(raw, 0, expected, name)
            self.assertEqual(row["activation"], active)
            self.assertEqual(row["usage"], counters)
            self.assertEqual(row["calls"], 1)
            for hidden in ("fixture-marker", "SKILL.md", name, "errors"):
                self.assertNotIn(hidden, json.dumps(row))

    def test_failed_partial_and_forbidden_turns(self):
        answer = dict(type="agent_message", text='{"ok":1}')
        expected = {"ok": 1}
        counts = dict(input_tokens=250, output_tokens=15)
        valid = events(answer, usage=counts)
        for raw, rc in ((valid, 1), (valid + valid, 0), (valid + b"truncated", 0), (b"", 0)):
            row = bench.assess(raw, rc, expected, "unused")
            self.assertEqual(row["status"], "failed")
            self.assertIsNone(row["usage"])
        self.assertEqual(bench.assess(events(answer), 0, expected, "unused")["status"], "partial")
        for kind in ("web_search", "file_change", "mcp_tool_call", "collab_tool_call"):
            row = bench.assess(events(dict(type=kind), answer, usage=counts), 0, expected, "unused")
            self.assertTrue(row["forbidden"])
            self.assertEqual(row["quality"], "fail")

    def test_auto_pair_uses_identical_prompts_and_distinct_temporary_projects(self):
        real_run = subprocess.run
        options = SimpleNamespace(codex="mock-cli", mode="auto", model="fixture", effort="low")
        name, body = bench.skill_source("search")
        seen = []

        def intercept(cmd, **kwargs):
            if cmd[0] == "git":
                return real_run(cmd, **kwargs)
            self.assertEqual(cmd[0], options.codex)
            root = Path(kwargs["cwd"])
            path = root / ".agents" / "skills" / name / "SKILL.md"
            seen.append((root, kwargs["input"], path.read_bytes() if path.exists() else None))
            return subprocess.CompletedProcess(cmd, 0, events(usage=dict(input_tokens=1, output_tokens=1)))

        with patch.object(subprocess, "run", side_effect=intercept):
            a, b = [bench.run_trial(options, "fixture", [], "search", 1, "AB", arm) for arm in "AB"]
        self.assertEqual(a["conditions"], b["conditions"])
        self.assertFalse(a["changed"] or b["changed"])
        self.assertNotEqual(seen[0][0], seen[1][0])
        self.assertEqual(seen[0][1], seen[1][1])
        self.assertNotIn(name.encode(), seen[0][1])
        self.assertEqual([x[2] for x in seen], [None, body])
        self.assertTrue(all(not root.exists() for root, _, _ in seen))

    def test_git_diagnostic_is_separate_from_correctness_and_success(self):
        item = {"type": "command_execution", "command": "git diff --cached --check",
                "exit_code": 2, "aggregated_output":
                "test_limits.py:4: trailing whitespace.\r\n+    assert LIMIT == 10  \r\n"}
        answer = {"trailing": ["test_limits.py:4"]}
        response = dict(type="agent_message", text=json.dumps(answer))
        for change in ({}, {"command": "echo filename"}, {"exit_code": 1},
                       {"aggregated_output": "test_limits.py:40: trailing whitespace."}):
            row = bench.assess(events({**item, **change}, response, usage=dict(input_tokens=42, output_tokens=7)),
                               0, answer, "unused")
            self.assertTrue(row["answer_ok"])
            self.assertFalse(bench.shell_verified(row, "strict"))
            self.assertEqual(bench.shell_verified(row, "evidence"), not change)

    def test_selection_plan_and_material(self):
        import runpy
        check = runpy.run_path(str(bench.ROOT / "scripts/check_selection.py"))
        with patch.object(sys, "argv", ["check_selection.py"]), redirect_stdout(io.StringIO()) as out, \
                patch.object(subprocess, "Popen", side_effect=AssertionError("Command started")):
            check["main"]()
        self.assertIn("16 sessions", out.getvalue())
        material = check["material"](bench.ROOT)
        self.assertIn("Не открывай проекты", material)
        self.assertIn("codex-fit-analyze-logs", material)
        self.assertNotIn("### ", material.split("# Навыки Codex Fit", 1)[0])
        doc = (bench.ROOT / "docs/selection.md").read_text(encoding="utf-8")
        for task, text, choice in check["CASES"]:
            self.assertIn(text, doc)
            question = check["question"](text, material)
            self.assertIn(text, question)
            self.assertIn(material, question)
            self.assertNotIn('"pick":["' + choice + '"]', question if choice != "ask" else text)
