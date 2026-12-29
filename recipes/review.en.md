---
name: codex-fit-review-checklist
description: Use to prepare a short code review checklist for a specific diff or pull request, with concrete checks and expected outcomes.
---

# Review checklist

**When** — you need checks for reviewing a specific patch.

**Skip** — you only need a PR description or a staged file check.

**How**
1. Confirm the change goal and scope. Match changed conditions, contracts and error paths to requirements.
2. If stored data or settings are affected, use a synthetic legacy example. Check that explicit choices survive and missing fields get the expected defaults. Flag possible data loss during migration.
3. Prioritize the most consequential risks. For each, specify a location, input or action and expected result.
4. Compare cases with existing tests. Distinguish evidence from open checks. Do not edit files or submit reviews.

**Return** — up to 5 `[ ]` items by risk with `file:line` references. Omit full diffs and generic advice.

**Check** — each item must follow from a change and have a clear pass criterion.

**Bad** — Check quality, performance and tests.

**Good** — [ ] cart.py:17 — with the new threshold of 50, shipping is free at 50 and still charged at 49.99.
