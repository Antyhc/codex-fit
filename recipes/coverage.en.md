---
name: codex-fit-check-test-coverage
description: Use to check whether existing tests cover a specific code change and identify cases where a regression could slip through.
---

# Check tests for a change

**When** — you need to find changed behavior that tests miss.

**Skip** — you need missed lines from a coverage report, a percentage or a failure diagnosis.

**How**
1. Read the relevant diff for changed conditions, boundary cases and expected outcomes.
2. Match each case to a test. Check that its input reaches the branch and its assertion would catch a wrong result.
3. Check for false positives. For a changed condition, pick an input that must be rejected. Which test would fail if the code always reported success? Flag a gap if none would.
4. If safe, run only those tests with the existing project runner. Report skips and setup failures separately.

**Return** — covered behavior, test names, run results and up to 3 gaps with inputs and expected outcomes. Omit full coverage reports.

**Check** — tie each coverage claim to a specific assertion. A coverage percentage alone is insufficient.

**Bad** — the coverage report for the entire repository.

**Good** — test_limit passed for 9 and 11. The boundary case is missing — a request at 10 should be allowed.
