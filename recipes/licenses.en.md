---
name: codex-fit-review-dependency-licenses
description: Use to inventory dependency licenses from local package files, an SBOM or SPDX metadata and flag missing or conflicting evidence.
---

# Dependency licenses

**When** — you need license sources and gaps for specific package versions.

**Skip** — you need to choose a project license or obtain a legal decision.

**How**
1. Confirm build scope. Match versions against the lockfile or SBOM. Separate direct and transitive packages, shipped and development dependencies.
2. Compare local metadata with LICENSE and NOTICE from the same version. Preserve SPDX AND, OR and WITH expressions.
3. Flag missing and conflicting evidence. Do not fetch packages or give legal conclusions.

**Return** — scope and up to 5 questions with package, version, license and source. Omit full license texts and package lists.

**Check** — verify version and path. Separate confirmed, disputed and unknown entries.

**Bad** — Everything is open source, so distribution is fine.

**Good** — demo-lib 2.1 — the manifest says MIT, LICENSE says Apache-2.0. Check the files from the shipped build.
