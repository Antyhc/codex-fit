---
name: codex-fit-explain-diff
description: Use to explain what a diff, pull request or patch changes for users and which behavior deserves review.
---

# Explain a diff or PR

**When** — you need to explain how a PR or patch changes behavior.

**Skip** — you need a PR description, commit message, release notes or review checklist.

**How**
1. Confirm the comparison range. For a PR with local refs, substitute them in `git diff --stat BASE...HEAD`.
2. Group edits by scenario. Separate behavior changes from renames and formatting.
3. Trace the same input through both versions. Flag gaps if the patch is incomplete.

**Return** — up to 3 before → after changes, one `file:line` each and the main open question. Omit the full diff.

**Check** — tie each claim to a changed line and compare with a test or caller.

**Bad** — A file-by-file account of all 40 files.

**Good** — cart.py:17 — an order of exactly 50 now gets free shipping. The test only covers 51.
