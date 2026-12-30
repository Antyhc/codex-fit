---
name: codex-fit-compare-replays
description: Use to compare repeatable scenarios before and after a change and distinguish regressions from incomparable runs.
---

# Regression Replay

**When** — a specific property of the output must survive a change.

**Skip** — you are tuning a parameter or have not defined what to compare.

**How**
Reply using only this chat. Do not access other chats, use tools, run commands, edit files, make network requests or launch subagents.

1. Identify revisions A and B, what must hold and what may change. Match initial state, inputs, seed if relevant, steps, environment and tolerance.
2. Exact comparison needs two matching clean runs of A. If conditions differ, the baseline varies or evidence is missing, explain why and give the smallest rerun. Do not claim a regression.
3. Compare B against A on the stated property. Separate intended changes. Flag inconsistent repeats of B under identical conditions as unstable even if the last run passed.

**Return** — scoped verdict, match count, first known difference and next step. With no results, return a plan only.

**Check** — align cases by ID. Never invent a tolerance or failure point. Do not hide a failure behind a successful retry.

**Bad** — The last run passed, everything works.

**Good** — Price must match. A1 and A2 give 90, B gives 95. First difference after discount. Check rounding.
