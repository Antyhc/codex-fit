---
name: codex-fit-audit-features
description: Use after implementation to match agreed requirements to observed results and flag claims that still lack evidence.
---

# Feature Audit

**When** — you need to verify promised behavior before delivery or handoff.

**Skip** — the brief is still open, or you need a code review or test plan.

**How**
Reply using only this chat. Do not access other chats, use tools, run commands, edit files, make network requests or launch subagents.

1. List agreed requirements in order. Keep IDs, split compound claims and exclude deferred work.
2. Match each to an observation on the requested revision and platform. A green build cannot prove UI behavior. Mark older evidence as historical.
3. Use verified for direct evidence and failed for a demonstrated contradiction. Use unverified for missing or conflicting evidence or a blocked environment.

**Return** — one line per claim with ID, verdict and a short reason. Suggest one next check for gaps.

**Check** — account for all claims. Missing evidence does not establish a missing feature. State the sample limits.

**Bad** — All tests passed, export is ready.

**Good** — E1 verified, the test opened the PNG. E2 unverified, no image of the labels. Next compare the labels with the reference.
