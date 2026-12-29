# Codex Fit skills

[Русский](README.ru.md) · [Install and undo](../docs/recipes.en.md)

Recipes are instructions for Codex. Saving them requires no extra software.
If the user's tasks are unclear, ask what they do most often. Skip existing equivalents even if named differently.
Suggest up to three useful options with a reason and a way to verify each. If nothing is missing, say so.
Only suggest software for a specific need. Give each tool its own number, official source, permissions and removal steps.
Wait for an explicit choice before making changes. Approving a skill does not approve any software.

| ID and file | Skill name | Task | Skip when |
|---|---|---|---|
| [logs](logs.en.md) | `codex-fit-analyze-logs` | you need error counts and locations | diagnosing a single crash |
| [search](search.en.md) | `codex-fit-search-code` | locate a literal string, key or name in source files | only function calls matter |
| [form](form.en.md) | `codex-fit-test-form` | a form, dialog or submit handler changes | submission cannot be isolated |
| [calls](calls.en.md) | `codex-fit-find-callers` | identify where a function or method is called | all text matches matter |
| [precommit](precommit.en.md) | `codex-fit-precommit` | review what would go into a commit | the user does not use Git |
| [trace](trace.en.md) | `codex-fit-debug-stacktrace` | explain one failure from its call stack | counting errors across a log |
| [coverage](coverage.en.md) | `codex-fit-check-test-coverage` | assess whether tests would catch a regression in the changed behavior | only a coverage percentage is needed |

After selection, open the ID links for chosen skills only. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Return the path, SHA-256 and an example of using `$<name>` in a new chat. On request, undo by removing only the new file with a matching hash.
