---
name: codex-fit-check-diff-safety
description: Use for a defensive review of a supplied diff for accidental secrets, expanded permissions or disabled safeguards.
---

# Diff safety check

**When** — you need to check a patch for exposed secrets or extra permissions.

**Skip** — no patch is specified or you only need the staged file list.

**How**
1. Review only the supplied patch locally. Redact values before output. Never send data or try credentials.
2. Look for added secrets and sensitive fields entering logs. Distinguish variable references from values.
3. Compare permissions and enabled protections before and after the edit. Check nearby context for scope.

**Return** — up to 3 findings with location, reason and safe correction. Omit values, key fragments and raw diffs.

**Check** — check against configuration scope and test placeholders. State the review limits.

**Bad** — Quoting the line that contains a key.

**Good** — ci.yml:6 — all jobs gained write access. Limit it to the publishing job.
