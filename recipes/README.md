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
| [changelog](changelog.en.md) | `codex-fit-draft-changelog` | you need release notes from the history between versions | you need to explain one PR or draft a commit message |
| [commit](commit.en.md) | `codex-fit-draft-commit` | you want a message for staged changes | nothing is staged or you only need a precommit check |
| [perf](perf.en.md) | `codex-fit-review-performance` | you need to explain latency or extra queries using measurements | you need to set up monitoring or run a load test |
| [failed](failed.en.md) | `codex-fit-triage-test-failures` | you need to diagnose failures from a test report | you’re checking for test gaps or tracing a single exception |
| [deps](deps.en.md) | `codex-fit-plan-dependency-update` | you need to assess a package version change | you only need to identify the installed version |
| [config](config.en.md) | `codex-fit-compare-configs` | you need to compare settings in two JSON files or two XML files | the formats differ or only formatting matters |
| [api](api.en.md) | `codex-fit-check-api-compatibility` | you need to know whether an older client or caller will still work | only internal code changes and the contract stays the same |
| [conflicts](conflicts.en.md) | `codex-fit-resolve-conflicts-plan` | you need to decide what to preserve from each side of a conflict | you only need to compare branches or explain a regular diff |
| [similar](similar.en.md) | `codex-fit-find-duplicate-code` | you need to compare repeated logic across locations | you only need text matches or callers of one function |
| [pr](pr.en.md) | `codex-fit-draft-pr` | you need ready-to-paste text for one PR | you only need a diff explanation, release notes or review checklist |
| [report](report.en.md) | `codex-fit-read-coverage-report` | you need gaps in changed code from a coverage report | there is no report or you need to assess test assertions |
| [licenses](licenses.en.md) | `codex-fit-review-dependency-licenses` | you need license sources and gaps for specific package versions | you need to choose a project license or obtain a legal decision |
| [sql](sql.en.md) | `codex-fit-read-query-plan` | you need to understand an expensive step in a supplied query plan | no plan is available or you need to trace repeated queries in application code |
| [todo](todo.en.md) | `codex-fit-triage-todos` | you need to decide which code comments still describe real work | you just need literal matches or tasks from an issue tracker |
| [ci](ci.en.md) | `codex-fit-group-ci-errors` | you need to explain failures across multiple build or check jobs | you need to diagnose one test or just count errors in a log |
| [async](async.en.md) | `codex-fit-review-async` | the result may depend on the order in which operations finish | you only need timing data or the operations cannot overlap |
| [review](review.en.md) | `codex-fit-review-checklist` | you need checks for reviewing a specific patch | you only need a PR description or a staged file check |

After selection, open the ID links for chosen skills only. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Return the path, SHA-256 and an example of using `$<name>` in a new chat. On request, undo by removing only the new file with a matching hash.
