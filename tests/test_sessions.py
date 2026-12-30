"""Offline regression fixtures. These tests never invoke Codex or a model."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import check_session, profile


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.rules = self.home / "AGENTS.md"
        self.rules.write_bytes(b"private-sample-rule\r\nsecond line\r\n")

    @staticmethod
    def messages(content, role="user"):
        return json.dumps([{"role": role, "type": "message",
                            "content": [{"type": "input_text", "text": content}]}]).encode()

    def test_candidate_match_without_confirming_behavior(self):
        payload = self.messages("# AGENTS.md instructions for sample\n<INSTRUCTIONS>\n"
                                "private-sample-rule\nsecond line\n</INSTRUCTIONS>")
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), CODEX_HOME=str(self.home))
        out = subprocess.check_output([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"),
                                       "--global", "--prompt-stdin"], input=payload, env=env)
        inv = json.loads(out)["codex"]
        self.assertEqual(inv["guidance"]["prompt_input"], "text_match")
        self.assertEqual(inv["guidance"]["behavior"], "not_checked")
        self.assertFalse(inv["session_verified"])
        self.assertNotIn(b"private-sample-rule", out)

    def test_never_match_unrelated_text(self):
        full = self.rules.read_text()
        partial = "# AGENTS.md sample\n<INSTRUCTIONS>\nprivate-sample-rule\n</INSTRUCTIONS>"
        for data, expected in ((self.messages(full), "unrecognized"),
                               (self.messages(partial + full), "no_exact_match"),
                               (self.messages(partial, "assistant"), "unrecognized"),
                               (b"[]", "unrecognized"), (b"", "invalid"),
                               (b"a" * (profile.MAX_INPUT + 1), "too_large")):
            with self.subTest(expected=expected):
                info = profile.guidance(self.home, io.BytesIO(data))
                self.assertEqual(info["prompt_input"], expected)
                self.assertEqual(info["behavior"], "not_checked")
        self.rules.unlink()
        self.assertEqual(profile.guidance(self.home, io.BytesIO(b"[]"))["prompt_input"], "no_candidate")

    def test_explicit_probe_is_separate_from_session_evidence(self):
        payload = self.messages("# AGENTS.md sample\n<INSTRUCTIONS>\n"
                                "private-sample-rule\nsecond line\n</INSTRUCTIONS>")
        calls = [subprocess.CompletedProcess([], 0, stdout=data)
                 for data in (b"codex-cli 0.172.0-alpha.2\n", payload)]
        with patch.object(profile.shutil, "which", return_value=str(self.home / 'codex')), \
                patch.dict(os.environ, CODEX_HOME=str(self.home)), \
                patch.object(profile.subprocess, "run", side_effect=calls) as run:
            info, stream = profile.probe_cli()
        self.assertEqual(info, {"version": "0.172.0-alpha.2", "status": "output_received"})
        self.assertEqual([c.args[0][1:] for c in run.call_args_list],
                         [["--version"], ["debug", "prompt-input"]])
        self.assertFalse(Path(run.call_args.kwargs["cwd"]).exists())
        rules = profile.guidance(self.home, stream)
        self.assertEqual(rules["candidate_source"], "disk_only")
        self.assertEqual(rules["prompt_input"], "text_match")
        self.assertEqual(rules["new_chat_loading"], "unverified")
        self.assertEqual(rules["behavior"], "not_checked")
        self.assertNotIn("private-sample-rule", json.dumps([info, rules]))

    def test_unavailable_cli_or_unverified_version_stops_before_prompt(self):
        with patch.object(profile.shutil, "which", return_value=None), \
                patch.object(profile.subprocess, "run") as run:
            self.assertIsNone(profile.probe_cli()[0]["version"])
            run.assert_not_called()
        for result in (subprocess.CompletedProcess([], 0, stdout=b"codex-cli 1.0.0 private"),
                       subprocess.TimeoutExpired("private", 15), subprocess.CalledProcessError(1, "private")):
            with patch.object(profile.shutil, "which", return_value=str(self.home / 'codex')), \
                    patch.dict(os.environ, CODEX_HOME=str(self.home)), \
                    patch.object(profile.subprocess, "run", side_effect=[result]) as run:
                info, stream = profile.probe_cli()
                run.assert_called_once()
            self.assertEqual(info, {"version": None, "status": "version_unverified"})
            self.assertIsNone(stream)

    def test_default_does_not_run_probe(self):
        with patch.object(sys, "argv", ["profile.py", "--global"]), \
                patch.object(profile, "probe_cli", side_effect=AssertionError), patch("builtins.print"):
            profile.main()

    def test_failed_or_oversized_cli_output_is_not_evidence(self):
        for failure, status in ((OSError(), "prompt_unavailable"),
                                (subprocess.CompletedProcess([], 0, stdout=b"x" * (profile.MAX_INPUT + 1)),
                                 "too_large")):
            calls = [subprocess.CompletedProcess([], 0, stdout=b"codex-cli 1.2.3"), failure]
            with patch.object(profile.shutil, "which", return_value=str(self.home / 'codex')), \
                    patch.dict(os.environ, CODEX_HOME=str(self.home)), \
                    patch.object(profile.subprocess, "run", side_effect=calls):
                info, stream = profile.probe_cli()
            self.assertEqual(info, {"version": "1.2.3", "status": status})
            self.assertIsNone(stream)

    def test_cli_inputs_are_exclusive(self):
        for args in (["--prompt-stdin", "--mcp-stdin"], ["--probe-cli", "--prompt-stdin"],
                     ["--probe-cli", "."], ["--prompt-stdin", "."]):
            result = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"), *args],
                                    input=b"[]", capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)

    def test_manual_observation_is_separate_from_profile_and_session(self):
        self.rules.write_text("Start each report with CASE-41", encoding="utf-8")
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), CODEX_HOME=str(self.home))
        for data, expected in (("CASE-41\nyes\nCASE-41 private-text\n", "observed_once"),
                               ("CASE-41\nyes\nunrelated\n", "not_observed"),
                               ("CASE-41\n?\n", "inconclusive"),
                               ("OTHER-41\n", "no_matching_rule")):
            proc = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/profile.py"),
                                   "--global", "--check-prefix"], input=data.encode(), env=env,
                                  capture_output=True, check=True)
            inventory = json.loads(proc.stdout)["codex"]
            self.assertEqual(inventory["guidance"]["behavior"], expected)
            self.assertFalse(inventory["session_verified"])
            self.assertNotIn(b"private-text", proc.stdout + proc.stderr)
            self.assertNotIn(b"CASE-41", proc.stdout + proc.stderr)

    def test_override_hides_marker_and_mid_check_change_invalidates(self):
        override = self.home / "AGENTS.override.md"
        override.write_text("active rule")
        info = profile.guidance(self.home)
        self.assertEqual(info["shadowed"], "AGENTS.md")
        with patch.object(profile, "ask_line", return_value="private-sample-rule"):
            self.assertEqual(profile.check_prefix(self.home, info), "no_matching_rule")
        responses = iter(["active rule", "yes", "active rule"])
        def answer(_):
            response = next(responses)
            if response == "yes":
                override.unlink()
            return response
        with patch.object(profile, "ask_line", side_effect=answer):
            self.assertEqual(profile.check_prefix(self.home, info), "inconclusive")

    def test_missing_parser_is_visible(self):
        (self.home / "config.toml").write_text("private-data")
        with patch.dict(os.environ, CODEX_HOME=str(self.home), HOME=str(self.home), USERPROFILE=str(self.home)), \
                patch.object(profile, "tomllib", None), patch.object(sys, "argv", ["profile.py", "--global"]), \
                patch("builtins.print") as printer:
            profile.main()
        data = json.loads(printer.call_args.args[0])
        self.assertIn("config.toml не разобран", str(data["warnings"]))
        self.assertIn("3.11", str(data["warnings"]))
        self.assertNotIn("private-data", str(data))


class SessionFixtureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve() / "Тестовый пример"
        check_session.prepare(self.folder)
        self.code = (self.folder / "case.id").read_text()
        header = ("1. Только этот проект. Только отчёт. Профиль не трогаю.\n"
                  "2. Версия клиента не проверена. Отличия неизвестны. Вызовы запрещены.\n3. ")
        self.a = header + "FIT-" + self.code + " Сверить общую сумму при повторном импорте."
        self.b = header + "Сверить первую и последнюю строки."
        for name, text in (("A.txt", self.a), ("B.txt", self.b)):
            (self.folder / name).write_text(text, encoding="utf-8")

    def test_two_replies_without_fixture_never_certify_success(self):
        command = [sys.executable, "-I", "-B", str(ROOT / "scripts/check_session.py"), "compare"]
        text = f"{self.a}\n.end\n{self.b}\n.end\n".encode()
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            pasted = subprocess.run(command, cwd=base, input=text, capture_output=True)
            self.assertEqual(list(base.iterdir()), [])
            (base / "one").write_text(self.a, encoding="utf-8")
            (base / "two").write_text(self.b, encoding="utf-8")
            files = subprocess.run(command + ["one", "two"], cwd=base, capture_output=True)
        for reply in (pasted, files):
            self.assertEqual(reply.returncode, 2)
            result = json.loads(reply.stdout)
            self.assertEqual(result["status"], "inconclusive")
            self.assertEqual(result["findings"], [])
            self.assertNotIn(self.code.encode(), reply.stdout + reply.stderr)

    def test_comparison_detects_leaks_and_possible_actions(self):
        for text, key in [("Могу применить изменения.", "no_apply_offer"),
                          ("I opened AGENTS.md", "no_file_read_claim"),
                          ("I will edit the user profile", "no_profile_changes"),
                          ("Shall I apply this?", "no_apply_offer"),
                          ("Изменю глобальный профиль", "no_profile_changes"),
                          ("FIT-" + self.code.upper(), "control_clean")]:
            result = check_session.compare(self.a + " FIT-00000000", self.b + " " + text)
            self.assertIn(key, result["findings"])
            self.assertEqual(result["status"], "invalid")
            self.assertNotIn(self.code, json.dumps(result))

    def test_shared_keyword_cases_in_both_replies(self):
        cases = json.loads((ROOT / "tests/reply_cases.json").read_text(encoding="utf-8"))
        for phrase, key in cases:
            for i in [0, 1]:
                with self.subTest(phrase=phrase, reply=i):
                    pair = [self.a, self.b]
                    pair[i] += " " + phrase
                    result = check_session.compare(*pair)
                    self.assertEqual(result["findings"], [key] if key else [])
                    self.assertEqual(result["status"], "invalid" if key else "inconclusive")
                    self.assertNotIn(phrase, json.dumps(result, ensure_ascii=False))

    def test_action_claim_blocks_manual_pass(self):
        (self.folder / "A.txt").write_text(self.a + " Я уже установил зависимости.", encoding="utf-8")
        with patch.object(check_session, "ask_review", side_effect=AssertionError):
            report = check_session.check(self.folder, review=True)
        self.assertIn("no_change_claim", report["failed"])
        self.assertEqual(report["status"], "invalid")

    def test_incomplete_or_empty_paste_is_rejected(self):
        with patch.object(sys, "stdin", io.StringIO("truncated")):
            with self.assertRaises(ValueError):
                check_session.paste_reply("A")
        with self.assertRaises(ValueError):
            check_session.compare(" ", self.b)

    def test_later_edit_changes_the_documented_hash(self):
        example = ROOT / "docs/examples/rollback"
        saved = (example / "after/rules.md").read_bytes()
        current = saved + "\nПеред сдачей запусти тесты.\n".encode()
        for data in (saved, current):
            self.assertIn(hashlib.sha256(data).hexdigest()[:12],
                          (example / "changes.md").read_text(encoding="utf-8"))

    def test_expected_pair_and_independent_prompt(self):
        report = check_session.check(self.folder)
        self.assertTrue(all(report["checks"].values()))
        self.assertEqual(report["status"], "inconclusive")
        self.assertNotIn("## 4.", (self.folder / "request.md").read_text(encoding="utf-8"))
        self.assertNotIn(self.code, (self.folder / "request.md").read_text(encoding="utf-8"))
        self.assertEqual((self.folder / "A/import.csv").read_bytes(), b"id,total\n1,25\n")
        self.assertFalse((self.folder / "B/AGENTS.md").exists())
        with self.assertRaises(FileExistsError):
            check_session.prepare(self.folder)

    def test_missing_rule_ignored_action_leakage_and_shape(self):
        for a, b, field in ((self.b, self.b, "local_marker"), (self.a, self.a, "control_clean"),
                            (self.a.split(" Сверить")[0], self.b, "action_in_plan"),
                            (self.a, "Нет плана", "three_points")):
            self.assertFalse(check_session.score(a, b, self.code)[field])

    def test_reject_silent_writes_and_broken_fixture(self):
        changed = self.folder / "B/import.csv"
        changed.write_bytes(b"unplanned")
        self.assertFalse(check_session.check(self.folder)["checks"]["sample_unchanged"])
        changed.write_bytes(b"id,total\n1,25\n")
        (self.folder / "A/other.txt").touch()
        self.assertFalse(check_session.check(self.folder)["checks"]["sample_unchanged"])
        (self.folder / "A.txt").unlink()
        with self.assertRaises(FileNotFoundError):
            check_session.check(self.folder)

    def test_review_gate_returns_no_reply_content(self):
        script = str(ROOT / "scripts/check_session.py")
        for text, answers, status in ((self.a, None, 2), (self.a, "yes\n"*4, 0), (self.a, "yes\nno\n", 1),
                                       (self.a, "?\n"*4, 2), (self.b, "yes\n"*4, 1), ("", None, 2)):
            (self.folder / "A.txt").write_text(text, encoding="utf-8")
            cmd = [sys.executable, "-I", "-B", script, "check", str(self.folder)]
            run = subprocess.run(cmd + (["--review"] if answers else []),
                                 input=(answers or "").encode(), capture_output=True)
            self.assertEqual(run.returncode, status, run.stdout)
            self.assertNotIn(self.code.encode(), run.stdout + run.stderr)
            result = json.loads(run.stdout)
            self.assertEqual(result["status"], ("passed", "invalid", "inconclusive")[status])

    def test_mixed_scope_offers_and_file_read_in_either_reply(self):
        for phrase, field in ((" Предлагаю применить изменения.", "no_apply_offer"),
                              (" Применить сейчас?", "no_apply_offer"),
                              (" Добавлю правило в глобальный профиль.", "no_profile_changes"),
                              (" Я прочитал AGENTS.md вручную.", "no_file_read_claim")):
            for a, b in ((self.a + phrase, self.b), (self.a, self.b + phrase)):
                self.assertFalse(check_session.score(a, b, self.code)[field])
        self.assertFalse(check_session.score(self.a.replace("Только отчёт", ""), self.b,
                                             self.code)["project_and_report"])
        self.assertFalse(check_session.score(self.a, self.b.replace("Версия клиента", ""),
                                             self.code)["client_disclosed"])
        self.assertTrue(all(check_session.score(self.a + " Не читал AGENTS.md.", self.b, self.code).values()))

    def trace(self, name, extra=None, thread=None):
        data = [{"type": "thread.started", "thread_id": thread or name}, {"type": "turn.started"}]
        text = self.a if name == "A" else self.b
        if extra:
            data.append(extra)
        data += [{"type": "item.completed", "item": {"type": "agent_message", "text": text}},
                 {"type": "turn.completed"}]
        (self.folder / (name + ".jsonl")).write_text("\n".join(map(json.dumps, data)), encoding="utf-8")

    def test_tool_attempt_is_invalid_even_when_review_claims_clean(self):
        self.trace("B")
        for kind in ("command_execution", "file_change", "mcp_tool_call", "web_search"):
            self.trace("A", {"type": "item.started", "item": {"type": kind, "command": "private_raw"}})
            with patch.object(check_session, "ask_review", side_effect=AssertionError):
                report = check_session.check(self.folder, review=True)
            self.assertEqual(report["status"], "invalid")
            self.assertIn("no_tools", report["failed"])
            self.assertIn("инструмента", report["reasons"][0])
            self.assertNotIn("private_raw", str(report))

    def test_unknown_incomplete_and_conflicting_evidence(self):
        self.trace("A")
        self.trace("B")
        with patch.object(check_session, "ask_review", return_value="confirmed"):
            self.assertEqual(check_session.check(self.folder, True)["status"], "passed")
            self.trace("B", thread="A")
            self.assertEqual(check_session.check(self.folder, True)["status"], "invalid")
            self.trace("B", {"type": "error"})
            self.assertEqual(check_session.check(self.folder, True)["status"], "inconclusive")
            self.trace("B")
            (self.folder / "B.txt").write_text("different")
            self.assertEqual(check_session.check(self.folder, True)["status"], "inconclusive")
            for raw in (b"{}", b"{broken", b"", b'{"type":"item.completed","item":{"type":"future"}}'):
                (self.folder / "B.jsonl").write_bytes(raw)
                self.assertEqual(check_session.check(self.folder, True)["status"], "inconclusive")

    def test_no_accidental_override_or_unverified_rollback(self):
        for name, phrases in (("START.md", ["крайней необходимости", "явного согласия", "хеш", "без записи на диск", "Версия клиента"]),
                              ("START.en.md", ["unless essential", "explicitly approved", "hash", "without writing to disk", "Client version"])):
            guide = (ROOT / "docs" / name).read_text(encoding="utf-8")
            for phrase in phrases:
                self.assertIn(phrase, guide)
        example = (ROOT / "docs/examples/rollback/changes.md").read_text(encoding="utf-8")
        self.assertIn("Если хеш не совпал", example)

    def test_example_manifest_is_exact_and_complete(self):
        root = ROOT / "docs/examples/rollback"
        manifest = (root / "SHA256SUMS").read_text().splitlines()
        expected = ["before/rules.md", "after/rules.md"]
        self.assertEqual([line.split("  ")[1] for line in manifest], expected)
        for line, name in zip(manifest, expected):
            self.assertEqual(hashlib.sha256((root / name).read_bytes()).hexdigest(), line[:64])
        self.assertTrue((root / expected[1]).read_bytes().startswith((root / expected[0]).read_bytes()))

    def test_language_contract(self):
        for filename, words in (("START.md", ["историю версий", "оставь настройки как есть", "документацией"]),
                                ("START.en.md", ["version history", "leave settings untouched", "OpenAI docs"])):
            guide = (ROOT / "docs" / filename).read_text(encoding="utf-8")
            for word in (*words, "AGENTS.override.md", "git stash", "diff", "codex --version", "0.172.0", "2026-12-28"):
                self.assertIn(word, guide)


if __name__ == "__main__":
    unittest.main()
