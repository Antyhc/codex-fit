---
name: codex-fit-triage-test-failures
description: Use to triage failing local or CI tests from a run report, including setup errors and expected versus actual results.
---

# Why tests failed

**When** — you need to diagnose failures from a test report.

**Skip** — you need to relate failures across CI jobs, check test gaps or trace a single exception.

**How**
1. Confirm the revision and run totals. Separate build, setup and assertion failures. Account for skips and retries.
2. Group failures by shared error and location. Identify the first independent failure in each group.
3. Compare expected and actual results in a representative test with the code. Do not edit assertions or restart CI.

**Return** — totals and up to 3 groups with a test name, cause or hypothesis and next step. Omit CI logs and full snapshots.

**Check** — reconcile grouped failures with the report. One failure does not establish flakiness.

**Bad** — Full logs from every job.

**Good** — 4 of 20 failed before assertions. All four, including test_total, lack rates.json. Check fixture setup.
