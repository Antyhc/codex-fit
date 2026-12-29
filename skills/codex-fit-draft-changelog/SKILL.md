---
name: codex-fit-draft-changelog
description: Use to draft release notes or a CHANGELOG entry from commits between two Git tags or revisions.
---

# Draft a changelog

**When** — you need release notes from the history between versions.

**Skip** — you need to explain one PR or draft a commit message.

**How**
1. Confirm the language and verify both local tags or revisions. If the old commit is not an ancestor of the new one, clarify scope. Do not fetch tags.
2. Use the verified revisions in `git log --oneline OLD..NEW`. Compare with `git diff --stat OLD NEW` and the key edits.
3. Group duplicates and exclude reverted changes. Follow project style. Highlight breaking changes and upgrade steps.

**Return** — a draft section with the range and short commit IDs. Omit raw logs and author names. Never edit files or publish a release.

**Check** — verify each entry against the final version and existing CHANGELOG. Never invent a release date.

**Bad** — Every commit subject in order.

**Good** — v1.2 → v1.3. Fixed — CSV export preserves empty cells (a13b901).
