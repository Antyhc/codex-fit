---
name: codex-fit-search-code
description: Search project source code for text or names with git grep or rg.
---

# Search source code

**When** — locate a literal string, key or name in source files.

**How**

1. Substitute the search text and directory below. Stay inside the project.
2. For tracked files use `git grep -n -F -e 'needle' -- src/`.
3. To include new files or search outside Git use `rg -n -F -- 'needle' src/`. Account for ignore rules and hidden files.

**Return** — matching line count and up to 5 relevant `file:line` locations with a brief explanation. Limit output locally.

**Check** — verify a match in the file. If empty, check the directory, case, exclusions and command errors.
