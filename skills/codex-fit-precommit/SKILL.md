---
name: codex-fit-precommit
description: Check before a Git commit. Report staged, unstaged and untracked files, partial staging and trailing whitespace on staged lines. Never stage or commit.
---

# Before a commit

**When** — review what would go into a commit.

**Skip** — only a commit message is needed.

**How**
With explicit approval for the trusted helper beside this SKILL.md, run `python3 -I -B <skill>/summary.py` from the project root (Windows · `py -3`). File lists and trailing whitespace only. Review secrets separately. Otherwise use the steps below.
Replace `<skill>` with the verified folder. Report any omissions (`omitted > 0`). Never download code.
1. Use `git status --short` to separate staged, unstaged and untracked files. Say if nothing is staged.
2. Compare `git diff --cached --stat` with the task. Review the staged diff locally for unintended files and secrets.
3. Run `git diff --cached --check`. Leave files and the index unchanged. Do not commit.

**Return** — staged summary, up to 5 issues with paths and lines, and any skipped checks. Omit the full diff and secret values.

**Check** — inspect exit codes. Repeat `git status --short` and flag discrepancies.

**Bad** — The full diff including configuration values.

**Good** — 2 staged files. Trailing space at app.py:15.
