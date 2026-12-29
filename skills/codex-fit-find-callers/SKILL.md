---
name: codex-fit-find-callers
description: Use to find callers of a function or method, list call sites and distinguish actual calls from other references to the symbol.
---

# Find call sites

**When** — identify where a function or method is called.

**Skip** — you need all text matches, including comments.

**How**
1. Resolve the definition and signature. Use an available language server to find all references.
2. Otherwise search for the name, imports and aliases. Check each hit, excluding declarations, comments and unrelated namesakes.
3. Flag callbacks, dynamic calls and unexamined modules separately.

**Return** — confirmed counts by file, up to 5 `file:line` locations and coverage limits. Omit raw search results.

**Check** — trace one call to its definition. Avoid claiming completeness if coverage is partial.

**Bad** — Every mention of save, including comments.

**Good** — Two calls to save() under src/ — app.ts:42 and form.ts:98. Dynamic calls unverified.
