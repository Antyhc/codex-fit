---
name: codex-fit-analyze-logs
description: Analyze large logs, count error codes and locate matching line numbers.
---

# Errors in large logs

**When** — you need error counts and locations.

**How**

1. Identify the error marker and code field from a sample. Ask if the format is unclear.
2. Stream the local file line by line to the end. Parse each JSONL line as JSON.
3. Count errors per code and keep the first three line numbers per code, starting at 1. Count unparsed lines separately.

**Return** — total errors, top 5 codes with counts and line numbers, number of omitted codes and unparsed lines. No raw log text.

**Check** — compare the sum across all codes with the error count. Verify the first and last error.
