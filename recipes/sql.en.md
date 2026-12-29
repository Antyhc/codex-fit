---
name: codex-fit-read-query-plan
description: Use to explain a slow SQL query from a supplied EXPLAIN or EXPLAIN ANALYZE plan without database access.
---

# SQL query plan

**When** — you need to explain an expensive SQL step in a supplied EXPLAIN plan.

**Skip** — no plan is available or you need to trace repeated queries in application code.

**How**
1. Identify the database engine, version and plan format. Use only supplied data. Never connect to the database or execute anything.
2. Separate estimates from actual rows and timings. Compare like units. Account for loops and parallelism.
3. Look for row growth, repeated reads and sorts spilling to disk. Avoid double-counting parent and child timings.

**Return** — up to 3 nodes with numbers, a hypothesis and one next check. Omit SQL, parameter values and the full plan.

**Check** — confirm units and loop counts. Never treat estimated cost as elapsed time.

**Bad** — Table scan. Add an index now.

**Good** — PostgreSQL — the node returned 800 rows per loop against an estimate of 8. Check filter selectivity and statistics freshness.
