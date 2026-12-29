---
name: codex-fit-plan-dependency-update
description: Use to plan a dependency upgrade or library migration before installing a new package version.
---

# Dependency upgrade plan

**When** — you need to assess a package version change.

**Skip** — you only need to identify the installed version.

**How**
1. Confirm package and target version. Compare manifest constraints with the locked version. Identify dependents.
2. Check available release notes for runtime requirements, compatibility and changed APIs in use. Flag gaps.
3. Propose a minimal step, checks on both versions and rollback. Do not run updates or change files.

**Return** — versions, up to 3 risks with project locations and a verification plan. Omit the full dependency tree and lockfile.

**Check** — match each incompatibility to a version and actual usage.

**Bad** — Upgrade every package at once.

**Good** — 1.8 → 2.0 removes readOld. Test its replacement at io.py:9 on an older file. Revert manifest and lockfile to undo.
