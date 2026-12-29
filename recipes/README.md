# Codex Fit skills

[Русский](README.ru.md) · [Install and undo](../docs/recipes.en.md)

Recipes are instructions for Codex. Saving them requires no extra software.
If tasks are unclear, ask for one recurring example and wait for the answer. Only suggest a skill when it addresses a real task, even if a related tool is installed.
Match the user's usual work without opening projects. Choose one skill per task. Skip equivalents even under another name.
Suggest up to three useful options with a reason and a way to verify each. If nothing is missing, say so.
Only suggest software for a specific need. Give each tool its own number, official source, permissions and removal steps.
Wait for an explicit choice before making changes. Approving a skill does not approve any software.

| ID and file | Skill name | When to use | Skip when |
|---|---|---|---|
| [logs](logs.en.md) | `codex-fit-analyze-logs` | you need counts by error code and line numbers in a log | you need the cause of one crash from a stack trace |
| [search](search.en.md) | `codex-fit-search-code` | locate a literal string, key or name in source files | only call sites for a specific function matter |
| [form](form.en.md) | `codex-fit-test-form` | you need to test form submission, errors and cancellation | only layout matters or a submission could reach a live service |
| [calls](calls.en.md) | `codex-fit-find-callers` | identify where a function or method is called | you need all text matches, including comments |
| [precommit](precommit.en.md) | `codex-fit-precommit` | review what would go into a commit | only a commit message is needed |
| [trace](trace.en.md) | `codex-fit-debug-stacktrace` | explain one failure from its call stack | there is no stack trace or you only need error counts |
| [coverage](coverage.en.md) | `codex-fit-check-test-coverage` | you need to find changed behavior that tests miss | you need a failure diagnosis or just a coverage percentage |
| [diff](diff.en.md) | `codex-fit-explain-diff` | you need to explain how a PR or patch changes behavior | you only need a commit message or release notes |
| [unused](unused.en.md) | `codex-fit-find-unused-code` | you need a shortlist of unused code in a module | you need callers of one method |
| [secrets](secrets.en.md) | `codex-fit-check-diff-safety` | you need to check a patch for exposed secrets or extra permissions | no patch is specified or you only need the staged file list |
| [changelog](changelog.en.md) | `codex-fit-draft-changelog` | you need release notes from commits between versions | you need to explain a single PR or draft a commit message |
| [commit](commit.en.md) | `codex-fit-draft-commit` | you want a message for staged changes | nothing is staged or you only need a precommit check |
| [perf](perf.en.md) | `codex-fit-review-performance` | you need to explain latency or extra queries using measurements | you need to set up monitoring or run a load test |
| [failed](failed.en.md) | `codex-fit-triage-test-failures` | you need to diagnose failures from a test report | you’re checking for test gaps or tracing a single exception |
| [deps](deps.en.md) | `codex-fit-plan-dependency-update` | you need to assess a package version change | you only need to identify the installed version |
| [config](config.en.md) | `codex-fit-compare-configs` | you need to compare settings in two JSON files or two XML files | the formats differ or only formatting matters |
| [api](api.en.md) | `codex-fit-check-api-compatibility` | you need to know if an older client will still work | only the internal implementation changed |

After selection, open the ID links for chosen skills only. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Return the path, SHA-256 and an example of using `$<name>` in a new chat. On request, undo by removing only the new file with a matching hash.
