---
name: codex-fit-group-ci-errors
description: Use to group CI logs across jobs and steps, separating likely root failures, retries and downstream effects.
---

# CI failure groups

**When** — you need to explain failures across multiple build or check jobs.

**Skip** — you need to diagnose one test or just count errors in a log.

**How**
1. Confirm run ID, revision and retries. Map jobs, steps, dependencies and final statuses from the supplied logs.
2. Find the first meaningful error before each final exit code. Group by step, diagnostic and cause.
3. Separate independent failures from downstream skips and cancellations. Flag missing evidence. Never rerun jobs.

**Return** — job counts by status and up to 3 groups with step, line and next check. Omit raw logs, environment variables and secrets.

**Check** — reconcile job totals without double-counting retries. Verify one original error per group.

**Bad** — Every step failed with exit code 1.

**Good** — Of 5 jobs, 2 failed during package setup and 3 were skipped. Missing lockfile at build:41 and lint:27. Check the working directory.
