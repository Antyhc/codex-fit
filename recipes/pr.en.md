---
name: codex-fit-draft-pr
description: Use to draft a pull request title and body from branch changes, with verification steps and risks for reviewers.
---

# PR description

**When** — you need ready-to-paste text for one PR.

**Skip** — you only need a diff explanation, release notes or review checklist.

**How**
1. Confirm the base branch and goal. For local refs, substitute their names in `git diff --stat BASE...HEAD`. Inspect the key changes.
2. Follow the project’s PR template. Describe the problem, user-visible outcome, risk and how to verify it.
3. Include only confirmed results. Label planned checks separately. Never create or publish the PR.

**Return** — a title and ready-to-paste description. Omit full patches, logs and internal discussions.

**Check** — verify claims against the branch changes. Exclude uncommitted local edits.

**Bad** — Many improvements. All tests passed.

**Good** — Preserve leading zeros in product IDs. CSV export keeps IDs as strings. Check that 0012 survives reimport. Tests were not run.
