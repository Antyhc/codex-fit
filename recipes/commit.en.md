---
name: codex-fit-draft-commit
description: Use to write a Git commit subject and body from staged changes and flag unrelated edits before committing.
---

# Draft a commit message

**When** — you want a message for staged changes.

**Skip** — nothing is staged or you only need a precommit check.

**How**
1. Compare `git diff --cached --stat` with the task. Stop if nothing is staged. Never stage files or commit.
2. Read relevant parts of `git diff --cached` locally. Identify unrelated changes and suggest splitting them.
3. Follow project style. Describe the outcome in the subject and the reason in the body if known.

**Return** — a ready-to-use message and up to 2 scope notes. Omit patches, secrets and full file lists.

**Check** — verify each claim against staged content. Exclude unstaged changes and unverified test results.

**Bad** — Updates, everything tested.

**Good** — “Preserve leading zeros in product IDs on CSV export.” README edits remain unstaged.
