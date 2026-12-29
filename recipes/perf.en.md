---
name: codex-fit-review-performance
description: Use to diagnose a slow operation, an N+1 query pattern or a timing regression from existing measurements.
---

# Performance review

**When** — you need to explain latency or extra queries using measurements.

**Skip** — you need to read an existing EXPLAIN plan, set up monitoring or run a load test.

**How**
1. Confirm the operation, input size, environment and warmup. If measurements are missing, ask for a small measured example.
2. Find the costliest path in the profile. For N+1 compare counts of the same query shape at two input sizes.
3. Map the observation to code. Separate evidence from hypotheses. Do not generate load.

**Return** — metric, input size, up to 3 locations and one check. Omit raw traces, SQL and request data.

**Check** — verify units and repeated results at equal load. Never promise an unmeasured speedup.

**Bad** — There is a loop, so this will be 10× faster.

**Good** — orders.py:42 — 11 and 101 queries for 10 and 100 orders. Possible N+1. Check customer lookups.
