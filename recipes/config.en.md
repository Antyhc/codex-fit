---
name: codex-fit-compare-configs
description: Use to compare two JSON configs or two XML configs by keys, types, attributes and element order.
---

# Compare JSON or XML

**When** — you need to compare settings in two JSON files or two XML files.

**Skip** — the formats differ or only formatting matters.

**How**
1. Confirm the two files and comparison direction. Parse locally. Disable XML DTDs and external entities. Stop on duplicate JSON keys.
2. Distinguish absent fields, nulls and type changes. Ignore JSON object key order. Respect XML namespaces.
3. Preserve array and child node order. Match by ID only under an agreed rule.

**Return** — change count and up to 5 safe paths with change types. Omit values, secrets and full files.

**Check** — verify one change against the originals. Report gaps and parse errors.

**Bad** — Both configuration files in full.

**Good** — 2 changes. /port changed from number to string. /retry was removed.
