---
name: codex-fit-find-duplicate-code
description: Use to find duplicate functions and near-identical code blocks before refactoring, including copies with renamed variables.
---

# Similar code

**When** — you need to compare repeated logic across locations.

**Skip** — you only need text matches or callers of one function.

**How**
1. Limit the search to the requested modules. Exclude dependencies and generated files. Search for distinctive operations or conditions.
2. Compare operation order, inputs, side effects and error handling. Allow for renamed local variables.
3. Distinguish shared logic from surface similarity. For each pair, explain what could be shared and what must stay separate. Leave files unchanged.

**Return** — up to 3 pairs of `file:line` locations, shared steps and key differences. Omit function bodies.

**Check** — trace both paths with the same input and an edge case. Flag unverified assumptions.

**Bad** — Merge all similar loops.

**Good** — csv.py:12 and xml.py:34 trim spaces. CSV skips empty fields, XML rejects them. Share only trimming.
