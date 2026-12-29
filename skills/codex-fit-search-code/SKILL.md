---
name: codex-fit-search-code
description: Use git grep or rg to find literal text in source files, such as a config key, a name or an error message.
---

# Search source code

**When** — locate a literal string, key or name in source files.

**Skip** — only call sites for a specific function matter.

**How**
1. Substitute the search text and directory below. Stay inside the project.
2. For tracked files use `git grep -n -F -e 'needle' -- src/`.
3. To include new files or search outside Git use `rg -n -F -- 'needle' src/`. Account for ignore rules and hidden files.

**Return** — matching line count and up to 5 relevant `file:line` locations with a brief explanation. Filter locally. Omit raw source lines.

**Check** — verify a match in the file. If empty, check the directory, case, exclusions and command errors.

**Bad** — The entire rg output with matching source lines.

**Good** — Two lines match retryLimit. src/api.ts:18 sets the limit, src/job.ts:9 reads it.
