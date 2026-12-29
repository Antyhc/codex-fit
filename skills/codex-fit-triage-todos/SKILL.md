---
name: codex-fit-triage-todos
description: Use to triage TODO, FIXME and HACK comments in source files by relevance, impact and priority.
---

# TODOs in code

**When** — you need to decide which TODO, FIXME and HACK comments still describe real work.

**Skip** — you just need literal matches or tasks from an issue tracker.

**How**
1. Confirm scope. For tracked files, replace src/ in `git grep -n -E 'TODO|FIXME|HACK' -- src/` with that directory. Filter locally.
2. Keep comments. Exclude string data and generated code. Compare the reminders with current behavior and tests.
3. Group duplicates. Describe impact and a next step. Leave files unchanged and do not open issues.

**Return** — comment count and up to 5 groups with priority, reason and `file:line`. Omit long quotes and the full list.

**Check** — verify one location per group. Flag uncertain items separately.

**Bad** — Every FIXME is urgent.

**Good** — 2 TODOs at export.py:18 and :31 concern lost leading zeros in product IDs. Check export of 0012 before release.
