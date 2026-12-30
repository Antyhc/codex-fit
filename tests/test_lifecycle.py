"""Rehearse file history with fixtures. Only the test writes or undoes edits.

The real snapshot reader and comparison engine evaluate every checkpoint.
No model runs, live profiles or installation commands are involved.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import snapshot


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name).resolve()
        self.folders = {key: home / key for key in ("profile", "Приложение", "control")}
        self.profile, self.project, self.control = self.folders.values()
        config = patch.dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                            CODEX_HOME=str(self.profile))
        config.start()
        self.addCleanup(config.stop)
        for folder in self.folders.values():
            folder.mkdir()
            (folder / "AGENTS.md").write_bytes(("Existing " + folder.name + "\r\n").encode())
            config_dir = folder if folder == self.profile else folder / ".codex"
            config_dir.mkdir(exist_ok=True)
            (config_dir / "config.toml").write_bytes(b"# Existing edit\n")
        self.before = self.files()

    def files(self):
        return {p: p.read_bytes() for folder in self.folders.values()
                for p in folder.rglob("*") if p.is_file()}

    def capture(self, folder):
        return snapshot.capture(folder, project=folder != self.profile)

    def proof(self, initial, folder, original, edited):
        # Build the record from independent bytes, then pass the snapshots
        # through exactly the same validation used by the offline HTML.
        record = (f"{sha256(original).hexdigest()}  before/AGENTS.md\n"
                  f"{sha256(edited).hexdigest()}  after/AGENTS.md\n")
        code = """
        const fit = require('./scripts/maintenance.cjs');
        const [a,b,record] = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
        const result = fit.compare(fit.readSnapshot(JSON.stringify(a)),
          fit.readSnapshot(JSON.stringify(b)), fit.readRecord(record));
        console.log(result.files.find(f=>f.name==='AGENTS.md').proof);
        """
        raw = json.dumps([initial, self.capture(folder), record]).encode()
        out = subprocess.check_output(["node", "-e", code], input=raw, cwd=ROOT, timeout=15)
        return out.decode("ascii").strip()

    @unittest.skipUnless(shutil.which("node"), "Requires Node.js for the comparison engine")
    def test_independent_undo_after_combined_change(self):
        global_rule = self.profile / "AGENTS.md"
        local_rule = self.project / "AGENTS.md"
        for target, other in ((global_rule, local_rule), (local_rule, global_rule)):
            with self.subTest(scope=target.parent.name):
                initial = self.capture(target.parent)
                for rule in (global_rule, local_rule):
                    rule.write_bytes(self.before[rule] + b"Fixture change\n")
                other_edit = other.read_bytes() + b"Later unrelated edit\n"
                other.write_bytes(other_edit)
                self.assertEqual(self.proof(initial, target.parent, self.before[target],
                                            self.before[target] + b"Fixture change\n"), "match")
                # Simulate the user's scoped undo in the disposable fixture.
                target.write_bytes(self.before[target])
                self.assertEqual(self.files(), {**self.before, other: other_edit})
                self.assertEqual(self.capture(target.parent)["files"], initial["files"])
                other.write_bytes(self.before[other])

    @unittest.skipUnless(shutil.which("node"), "Requires Node.js for the comparison engine")
    def test_conflict_requires_new_review_before_selective_undo(self):
        initial = self.capture(self.project)
        path = self.project / "AGENTS.md"
        original = self.before[path]
        change = b"Fixture change\n"
        later = b"Later manual edit\n"
        path.write_bytes(original + change + later)
        current = self.files()
        self.assertEqual(self.proof(initial, self.project, original, original + change), "drift")
        self.assertEqual(self.proof(initial, self.project, b"wrong baseline", original + change), "baseline")
        self.assertEqual(self.files(), current)
        # Rehearse a separate reviewed edit on the new baseline.
        reviewed = self.capture(self.project)
        updated = current[path].replace(change, b"", 1)
        path.write_bytes(updated)
        self.assertEqual(self.proof(reviewed, self.project, current[path], updated), "match")
        self.assertEqual(self.files(), {**self.before, path: original + later})

    def test_unverified_version_stays_unknown_and_guides_stop_before_edits(self):
        probe = subprocess.CompletedProcess([], 0, stdout=b"codex-cli unknown")
        with patch.object(snapshot.profile.shutil, "which", return_value=str(self.profile / "codex")), \
                patch.object(snapshot.profile.subprocess, "run", return_value=probe) as invoked:
            result = snapshot.capture(self.profile, check_version=True)
            invoked.assert_called_once()
            self.assertEqual(invoked.call_args[0][0][1:], ["--version"])
        self.assertIsNone(result["version"])
        self.assertEqual(self.files(), self.before)
        for name, stop in (("START.md", "Остановись на шаге 3"),
                           ("START.en.md", "Stop at step 3")):
            guide = (ROOT / "docs" / name).read_text(encoding="utf-8")
            section = guide.split("\n## 2.", 1)[1].split("\n## 3.", 1)[0]
            self.assertIn("codex --version", section)
            self.assertIn(stop, section)


if __name__ == "__main__":
    unittest.main()
