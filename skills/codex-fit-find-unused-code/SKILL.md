---
name: codex-fit-find-unused-code
description: Use to identify potentially dead functions, classes, imports or exports before planning a cleanup.
---

# Unused code

**When** — you need a shortlist of unused code in a module.

**Skip** — you need callers of one method.

**How**
1. Limit candidates to the requested module. Start with existing compiler or linter diagnostics.
2. Check symbol references and text matches, including tests, routes, config, re-exports and runtime lookups by name.
3. Mark public APIs and plugins as uncertain if external callers are unknown. Do not remove anything.

**Return** — up to 5 candidates with `file:line`, evidence and the next check. Omit full reference lists.

**Check** — verify search scope using a known live symbol. Zero matches alone are inconclusive.

**Bad** — No hits, deleting every handler.

**Good** — fmt.py:21 — private _pad has no references and a linter warning. Keep exportCsv, which the registry calls.
