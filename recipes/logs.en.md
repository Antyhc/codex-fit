---
name: codex-fit-analyze-logs
description: Summarize large log files and JSONL errors. Use when asked to count ERROR records, group by code, find first line numbers or count malformed records without printing raw lines.
---

# Errors in large logs

**When** — you need counts by error code and line numbers in a log.

**Skip** — you need the cause of one crash from a stack trace.

**How**
With explicit approval for the trusted helper beside this SKILL.md, run `python3 -I -B <skill>/summary.py app.jsonl` from the project root (Windows · `py -3`). Only for JSONL with level ERROR and code. Otherwise use the steps below.
Replace `<skill>` with the verified folder. Report any omissions (`omitted > 0`). Never download code.
1. Identify the error marker and code field from a sample. Ask if the format is unclear.
2. Stream the local file line by line to the end. Parse each JSONL line as JSON.
3. Count errors per code and keep the first three line numbers per code, starting at 1. Count unparsed lines separately.

**Return** — total errors, top 5 codes with counts and line numbers, number of omitted codes and unparsed lines. No raw log text.

**Check** — compare the sum across all codes with the error count. Verify the first and last error.

**Bad** — Thousands of raw log lines.

**Good** — 3 errors. E_IO ×2 (lines 1 and 3), E_NET ×1 (line 2). Nothing skipped.
