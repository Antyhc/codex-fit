---
name: codex-fit-find-callers
description: Find all calls to a function or method and distinguish calls from other references.
---

# Find call sites

**When** — identify where a function or method is called.

**How**

1. Resolve the definition and signature. Use an available language server to find all references.
2. Otherwise search for the name, imports and aliases. Check each hit, excluding declarations, comments and unrelated namesakes.
3. Flag callbacks, dynamic calls and unexamined modules separately.

**Return** — confirmed counts by file, up to 5 `file:line` locations and coverage limits. List all if requested.

**Check** — trace one call to its definition. Avoid claiming completeness if coverage is partial.
