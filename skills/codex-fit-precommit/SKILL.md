---
name: codex-fit-precommit
description: Use before a Git commit to review staged changes for unintended files, secrets and whitespace errors without editing or committing.
---

# Before a commit

**When** — review what would go into a commit.

**Skip** — only a commit message is needed.

**How**
1. Use `git status --short` to separate staged, unstaged and untracked files. Say if nothing is staged.
2. Compare `git diff --cached --stat` with the task. Review the staged diff locally for unintended files and secrets.
3. Run `git diff --cached --check`. Leave files and the index unchanged. Do not commit.

**Return** — staged summary, up to 5 issues with paths and lines, and any skipped checks. Omit the full diff and secret values.

**Check** — inspect exit codes. Repeat `git status --short` and flag discrepancies.

**Bad** — The full diff including configuration values.

**Good** — 2 staged files. Trailing space at app.py:15.
