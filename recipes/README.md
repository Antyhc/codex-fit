# Codex Fit skills

[Русский](README.ru.md) · [Install and undo](../docs/recipes.en.md)

Recipes are instructions for Codex. Saving them requires no extra software.
If the user's tasks are unclear, ask what they do most often. Skip existing equivalents even under another name. Pick the closest match per task.
Suggest up to three useful options with a reason and a way to verify each. If nothing is missing, say so.
Only suggest software for a specific need. Give each tool its own number, official source, permissions and removal steps.
Wait for an explicit choice before making changes. Approving a skill does not approve any software.

| ID and file | Skill name | Task | Skip when |
|---|---|---|---|
| [logs](logs.en.md) | `codex-fit-analyze-logs` | you need error counts and locations | you need the cause of one crash from a stack trace |
| [search](search.en.md) | `codex-fit-search-code` | locate a literal string, key or name in source files | only call sites for a specific function matter |
| [form](form.en.md) | `codex-fit-test-form` | a form, dialog or submit handler changes | test submissions could reach a live service |
| [calls](calls.en.md) | `codex-fit-find-callers` | identify where a function or method is called | you need all text matches, including comments |
| [precommit](precommit.en.md) | `codex-fit-precommit` | review what would go into a commit | only a commit message is needed |
| [trace](trace.en.md) | `codex-fit-debug-stacktrace` | explain one failure from its call stack | you need counts by error code |
| [coverage](coverage.en.md) | `codex-fit-check-test-coverage` | check tests for changed behavior | a failing test needs diagnosis |
| [diff](diff.en.md) | `codex-fit-explain-diff` | you need a behavior summary before reviewing changes | only a commit message is needed |
| [unused](unused.en.md) | `codex-fit-find-unused-code` | you need a shortlist of unused code in a module | you need callers of one method |
| [secrets](secrets.en.md) | `codex-fit-check-diff-safety` | you need a safety check of a specific change | you only need to review staged file selection |
| [changelog](changelog.en.md) | `codex-fit-draft-changelog` | you need user-facing changes for a release | you want to understand a single open PR |
| [commit](commit.en.md) | `codex-fit-draft-commit` | you want a message for staged changes | you only need a precommit check |
| [perf](perf.en.md) | `codex-fit-review-performance` | you need to explain latency under a known workload | you only need to set up monitoring |
| [failed](failed.en.md) | `codex-fit-triage-test-failures` | a failed test run needs a first debugging step | you need to find missing tests |
| [deps](deps.en.md) | `codex-fit-plan-dependency-update` | you need to assess a package version change | you only need to identify the installed version |
| [config](config.en.md) | `codex-fit-compare-configs` | you need meaningful differences between settings | only text formatting matters |
| [api](api.en.md) | `codex-fit-check-api-compatibility` | you need to know if an older client will still work | only the internal implementation changed |

After selection, open the ID links for chosen skills only. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Return the path, SHA-256 and an example of using `$<name>` in a new chat. On request, undo by removing only the new file with a matching hash.
