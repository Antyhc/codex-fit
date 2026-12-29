---
name: codex-fit-draft-changelog
description: Use to draft release notes or a CHANGELOG entry from the commits between two versions.
---

# Draft a changelog

**When** — you need release notes from commits between versions.

**Skip** — you need to explain a single PR or draft a commit message.

**How**
1. Confirm the range and release language. Substitute local refs in `git log --oneline BASE..HEAD`. Include merges.
2. Group related work. Check reverts and duplicates against the final diff and existing CHANGELOG.
3. Follow project style. Highlight breaking changes and required actions. Never invent a version or date.

**Return** — a draft section with short commit IDs. Omit raw logs and author names. Leave files unchanged.

**Check** — verify each entry against the final version. Exclude reverted changes and internal edits with no user impact.

**Bad** — Every commit subject in order.

**Good** — Fixed — CSV export preserves empty cells (a13b901).
