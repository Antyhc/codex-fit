---
name: codex-fit-review-async
description: Use to check asynchronous logic for race conditions, stale responses and state updates after cancellation.
---

# Async code

**When** — the result may depend on the order in which operations finish.

**Skip** — you only need timing data or the operations cannot overlap.

**How**
1. Identify the expected rule, shared state and writers. Mark suspension, cancellation and restart points.
2. Trace two operations in different orders. Check serialization, locks and freshness checks before writes.
3. Keep only sequences allowed by the code. Label unknown runtime guarantees as assumptions. Leave code unchanged.

**Return** — up to 3 risks with `file:line`, event order, broken rule and a test. Omit full traces and source listings.

**Check** — propose a test with controlled completion order. Avoid random delays.

**Bad** — Every await is dangerous.

**Good** — search.ts:42 — A returns after B and overwrites newer results. In a test, finish B, then A and assert the screen still shows B.
