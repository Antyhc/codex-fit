---
name: codex-fit-analyze-logs
description: Use to summarize errors in a large log or JSONL file, count occurrences by code and report matching line numbers.
---

# Errors in large logs

**When** — you need counts by error code and line numbers in a log.

**Skip** — you need the cause of one crash from a stack trace.

**How**
1. Identify the error marker and code field from a sample. Ask if the format is unclear.
2. Stream the local file line by line to the end. Parse each JSONL line as JSON.
3. Count errors per code and keep the first three line numbers per code, starting at 1. Count unparsed lines separately.

**Return** — total errors, top 5 codes with counts and line numbers, number of omitted codes and unparsed lines. No raw log text.

**Check** — compare the sum across all codes with the error count. Verify the first and last error.

**Bad** — Thousands of raw log lines.

**Good** — 3 errors. E_IO ×2 (lines 1 and 3), E_NET ×1 (line 2). Nothing skipped.
