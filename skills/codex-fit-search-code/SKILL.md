---
name: codex-fit-search-code
description: Search tracked source files for exact case-sensitive text with git grep. Count matching lines per query and locate the first hit per file. Use rg for untracked files.
---

# Search source code

**When** — locate a literal string, key or name in source files.

**Skip** — only call sites for a specific function matter.

**How**
With explicit approval for the trusted helper beside this SKILL.md, run `python3 -I -B <skill>/summary.py 'retry.limit' src` from the project root (Windows · `py -3`). Only for tracked text files, case-sensitive. Otherwise use the steps below.
Replace `<skill>` with the verified folder. Report any omissions (`omitted > 0`). Never download code.
1. Substitute the search text and directory below. Stay inside the project.
2. For tracked files use `git grep -n -F -e 'needle' -- src/`.
3. To include new files or search outside Git use `rg -n -F -- 'needle' src/`. Account for ignore rules and hidden files.

**Return** — matching line count and up to 5 relevant `file:line` locations with a brief explanation. Filter locally. Omit raw source lines.

**Check** — verify a match in the file. If empty, check the directory, case, exclusions and command errors.

**Bad** — The entire rg output with matching source lines.

**Good** — Two lines match retryLimit. src/api.ts:18 sets the limit, src/job.ts:9 reads it.
