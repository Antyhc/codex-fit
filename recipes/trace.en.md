---
name: codex-fit-debug-stacktrace
description: Use to diagnose a specific failure from a stack trace, traceback or exception chain and locate the relevant line in project code.
---

# Debug a stack trace

**When** — explain one failure from its call stack.

**Skip** — there is no stack trace or you only need error counts.

**How**
1. Trace the exception chain to the original error. Omit secrets, personal data and absolute paths.
2. Walk from the failure to the nearest project frame. Check that line against the failing revision.
3. Inspect the operation and its inputs. Separate evidence from guesses. Identify any missing context.

**Return** — error type, up to 3 `file:line` locations, likely cause and one next step. Omit the full trace and variable values.

**Check** — reproduce with synthetic input if safe. Otherwise mark the cause as unconfirmed.

**Bad** — the entire trace and local variable values.

**Good** — KeyError at parser.py:18. Reproduced with an empty object missing the id key. Check whether id is required.
