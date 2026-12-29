---
name: codex-fit-resolve-conflicts-plan
description: Use to plan a Git merge, rebase or cherry-pick conflict resolution without changing files or the index.
---

# Git conflict plan

**When** — you need to decide what to preserve from each side of a conflict.

**Skip** — you only need to compare branches or explain a regular diff.

**How**
1. Identify the operation from `git status`. Use `git ls-files -u` to find paths and available index stages.
2. Compare the base and both sides. Account for deletions and renames. In a rebase, identify the replayed commit before interpreting ours and theirs.
3. Describe both intents and how to preserve them. Leave incompatible choices to the user. Keep files and Git state unchanged.

**Return** — file count, up to 3 proposals with paths and open questions. Omit source listings and full conflict blocks.

**Check** — account for every conflicted path and propose a behavior check for each side.

**Bad** — Accept ours everywhere.

**Good** — price.py — one branch adds a discount, the other rounds prices. Confirm the order and check the total for a fractional price.
