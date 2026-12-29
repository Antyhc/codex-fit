---
name: codex-fit-read-coverage-report
description: Use to match an existing LCOV, Cobertura or coverage.py report to a diff and find uncovered changed lines.
---

# Coverage report

**When** — you need gaps in changed code from a coverage report.

**Skip** — there is no report or you need to assess test assertions.

**How**
1. Match the report revision to the new code. Map paths including renames. If revisions differ, ask for a matching report.
2. Intersect added diff lines with executable lines in the report. Separate zero hits, missed branches and missing data.
3. Prioritize gaps likely to hide regressions. Suggest an input and expected result for each. Do not collect new coverage.

**Return** — covered versus measured line counts, up to 3 locations, cases and limits. Omit the full report and source files.

**Check** — verify line numbers against the new version. Exclude unknown lines from the uncovered count.

**Bad** — 95% across the project. Looks fine.

**Good** — 7 of 8 measured lines covered. No hits at tax.py:42. Check that a zero rate returns the original amount.
