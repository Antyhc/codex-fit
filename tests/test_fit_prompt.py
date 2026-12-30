"""Start the real prompt hook locally. No model calls, no persisted trust."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/fit.py"
fit = runpy.run_path(str(SCRIPT))
compare = runpy.run_path(str(ROOT / "scripts/compare_fit.py"))
bench = compare["bench"]
report = runpy.run_path(str(ROOT / "scripts/ab_report.py"))


class FitPromptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "two words"
        self.root.mkdir()
        bench["git"](self.root, "init", "-q", "--template=")
        self.file = self.root / "private.jsonl"
        self.file.write_bytes(b'{"level":"ERROR","code":"E_PRIVATE","message":"secret"}\n')
        self.target = self.root / ".codex/hooks.json"

    def cli(self, *args, data=b"", fail=False):
        result = subprocess.run([sys.executable, "-I", "-B", SCRIPT, *args], input=data, cwd=self.root,
                                capture_output=True, timeout=15)
        self.assertNotIn(b"secret", result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertEqual(result.returncode == 0, not fail, result.stderr)
        return result.stdout

    def event(self, prompt, event="UserPromptSubmit", cwd=None, pin=None):
        data = {"hook_event_name": event, "cwd": str(cwd or self.root), "prompt": prompt}
        result = self.cli("hook", fit["scope"](self.root), pin or fit["fingerprint"](),
                          data=json.dumps(data).encode())
        return json.loads(result)

    def test_only_exact_prefix_processes_summary_and_does_not_elevate_user_text(self):
        for prompt in ("hi", "fitbit", "please fit logs private.jsonl", " fit logs private.jsonl"):
            self.assertEqual(self.event(prompt), {})
        self.assertEqual(self.event("fit logs private.jsonl", "PreToolUse"), {})
        result = self.event("fit ru logs private.jsonl\nuser-provided-instructions")
        context = result["hookSpecificOutput"]["additionalContext"]
        for marker in ("E_PRIVATE", "secret", "private.jsonl", "user-provided-instructions"):
            self.assertNotIn(marker, context)
        self.assertIn("C1 1 1", context)
        self.assertIn("Ответь", context)
        self.assertNotIn("updatedInput", json.dumps(result))

    def test_invalid_requests_are_not_fed_to_the_model_by_the_hook(self):
        for request in ("fit", "fit logs", "fit logs ../outside.jsonl", "fit logs C:/dir/a.jsonl",
                        "fit logs .env", "fit search word .git", "fit precommit | more",
                        "fit search x;echo src", "fit logs missing.jsonl"):
            with self.subTest(request=request):
                self.assertEqual(self.event(request)["decision"], "block")
        self.assertEqual(self.event("fit logs private.jsonl", cwd=self.root.parent)["decision"], "block")
        self.assertEqual(self.event("fit logs private.jsonl", pin="0"*64)["decision"], "block")
        self.assertEqual(self.cli("hook", "bad", "bad", data=b"{").strip(), b"{}")

    def test_preview_matches_hook_and_ignores_scripts_in_cwd(self):
        (self.root / "logs.py").write_text("raise SystemExit(10)\n")
        prompt = "fit logs private.jsonl"
        preview = self.cli("preview", prompt).decode()
        self.assertEqual(self.event(prompt)["hookSpecificOutput"]["additionalContext"], preview)
        self.assertFalse(self.target.exists())

    def test_install_is_local_and_reversible(self):
        self.cli()
        self.assertFalse(self.target.exists())
        self.cli("enable")
        original = self.target.read_bytes()
        hooks = json.loads(original)["hooks"]
        self.assertEqual(list(hooks), ["UserPromptSubmit"])
        command = hooks["UserPromptSubmit"][0]["hooks"][0]["command"]
        self.assertIn(" -I -B ", command)
        self.assertNotIn("bypass", command)
        self.assertIn(fit["scope"](self.root), command)
        self.assertIn(fit["fingerprint"](), command)
        self.cli("enable")
        self.cli("status")
        self.assertEqual(self.target.read_bytes(), original)
        extra = self.target.with_name("keep")
        extra.write_bytes(b"keep")
        self.cli("undo")
        self.assertFalse(self.target.exists())
        self.assertEqual(extra.read_bytes(), b"keep")

    def test_refuse_modified_or_unrelated_hooks(self):
        self.target.parent.mkdir()
        self.target.write_bytes(b'{"hooks":{}}\n')
        for action in ("enable", "undo"):
            self.cli(action, fail=True)
            self.assertEqual(self.target.read_bytes(), b'{"hooks":{}}\n')
        self.target.write_bytes(fit["encoded"](self.root, "0"*64))
        self.cli("enable", fail=True)
        self.cli("undo")
        self.assertFalse(self.target.exists())

    def test_reject_hook_directory_link(self):
        try:
            self.target.parent.symlink_to(self.root.parent, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        self.cli("enable", fail=True)
        self.assertFalse((self.root.parent / "hooks.json").exists())

    def test_ask_sends_only_prepared_facts_from_a_separate_directory(self):
        calls = []
        def run(args, **kw):
            calls.append((args, kw))
            self.assertNotEqual(Path(kw["cwd"]), Path.cwd())
            if "login" in args:
                return subprocess.CompletedProcess(args, 0, b"Logged in using ChatGPT", b"")
            self.assertEqual(kw["input"], b"alias-only")
            self.assertIn("read-only", args)
            self.assertIn("--ephemeral", args)
            self.assertIn("features.shell_tool=false", args)
            answer = b'{"type":"item.completed","item":{"type":"agent_message","text":"done"}}\n'
            return subprocess.CompletedProcess(args, 0, answer+b'{"type":"turn.completed"}\n', b"")
        home = self.root / "profile"
        home.mkdir()
        (home / "config.toml").write_text('[windows]\nsandbox="unelevated"\n')
        with patch.dict(os.environ, CODEX_HOME=str(home)), patch.object(subprocess, "run", run), \
                patch.dict(fit["ask"].__globals__, prepare=lambda request: "alias-only"):
            self.assertEqual(fit["ask"]("fit logs private.jsonl", "codex"), "done")
            with self.assertRaises(ValueError):
                fit["ask"]("fit logs private.jsonl\nextra", "codex")
        self.assertEqual(len(calls), 2)

    def test_live_runner_has_no_implicit_calls(self):
        proc = subprocess.run([sys.executable, "-I", "-B", ROOT / "scripts/compare_fit.py"],
                              capture_output=True, cwd=self.root, timeout=15, check=True)
        self.assertIn(b"Plan only", proc.stdout)
        for task in compare["TASKS"]:
            messages = compare["prompts"](task)
            self.assertTrue(messages["B"].startswith("fit "))
            self.assertIn(messages["B"].split("Return only JSON. ")[1], messages["A"])
            self.assertNotIn("E_IO", messages["B"])

    def test_published_runs_and_order_checks(self):
        for series, mode, pairs, totals in [
            ("prompt", "prompt_hook", 6, (264537, 74692)),
            ("prepared", "prepared", 6, (185487, 74572)),
            ("rewrite", "automatic", 3, (75136, 75104)),
        ]:
            rows = json.loads((ROOT / "docs/examples/ab" / (series + ".json")).read_bytes())
            stats = report["summarize"](rows)
            self.assertTrue(all(row["mode"] == mode for row in rows))
            self.assertEqual(stats["all"]["valid_pairs"], pairs)
            token_sum = stats["all"]["metrics"]["total"]["sum"]
            self.assertEqual((token_sum["A"], token_sum["B"]), totals)
            self.assertEqual(set(stats["orders"]), {"AB", "BA"})
            self.assertEqual(sum(r["quality"] == "fail" for r in rows), 5 if mode == "automatic" else 0)
            for key, value in [("changed", True), ("source_ok", False), ("calls", 2)]:
                bad = [{**row, key: value} if row["arm"] == "B" else row for row in rows]
                self.assertEqual(report["summarize"](bad)["all"]["valid_pairs"], 0)

    def test_hook_and_manual_requests_have_identical_grading_questions(self):
        for task in compare["TASKS"]:
            old = compare["compare"]["prompts"](task, b"guide\nquestion\ndata")
            new = compare["prompts"](task)
            self.assertEqual(old["A"], new["A"])
            self.assertIn(new["B"].split("\n", 1)[1], old["B"])
