# Codex Fit skills

[Русский](README.ru.md) · [Game Development](profiles/game-development.md) · [Install and undo](../docs/recipes.en.md)

**Plan only until an explicit choice.** Stay out of projects. Never run recipes, expose secrets, make changes or install anything during selection.

1. If the task is unclear, ask “What do you often have to do by hand?” and wait.
2. Check what the skills, `AGENTS.md` rules and available tools in the Codex profile already cover. Skip equivalents under any name. If you cannot verify a capability, mark it unknown and avoid assuming it is missing.
3. Pick the skills that fit, even all 33 if each is useful. Put the most useful first. Give each a number, ID, manual step it simplifies and a way to check it. If everything is covered, explain why and stop.
4. Separately consider tools for repeated work. For large logs, code search and Git checks before a commit, consider the [local helpers](../docs/recipes.en.md#helpers) `logs.py`, `search.py` and `precommit.py`. Recommend only tools that simplify a specific task. Never download or run software during selection.

Ask the user to approve the whole recommended set of skills for all projects in one reply or choose a subset by number. Wait for explicit approval.
Saving skills needs no extra software. If the task needs an additional tool, explain why and list its official source, permissions and removal steps. Get separate approval for each tool before installing it.

| ID and file | Skill name | When to use | Skip when |
|---|---|---|---|
| [logs](logs.en.md) | `codex-fit-analyze-logs` | you need counts by error code and line numbers in a log | you need the cause of one crash from a stack trace |
| [search](search.en.md) | `codex-fit-search-code` | locate a literal string, key or name in source files | only call sites for a specific function matter |
| [form](form.en.md) | `codex-fit-test-form` | you need to test form submission, errors and cancellation | only layout matters or a submission could reach a live service |
| [calls](calls.en.md) | `codex-fit-find-callers` | identify where a function or method is called | you need all text matches, including comments |
| [precommit](precommit.en.md) | `codex-fit-precommit` | review what would go into a commit | only a commit message is needed |
| [trace](trace.en.md) | `codex-fit-debug-stacktrace` | explain one failure from its call stack | there is no stack trace or you only need error counts |
| [coverage](coverage.en.md) | `codex-fit-check-test-coverage` | you need to find changed behavior that tests miss | you need missed lines from a coverage report, a percentage or a failure diagnosis |
| [diff](diff.en.md) | `codex-fit-explain-diff` | you need to explain how a PR or patch changes behavior | you need a PR description, commit message, release notes or review checklist |
| [unused](unused.en.md) | `codex-fit-find-unused-code` | you need a shortlist of unused code in a module | you need callers of one method |
| [secrets](secrets.en.md) | `codex-fit-check-diff-safety` | you need to check a patch for exposed secrets or extra permissions | no patch is specified or you only need the staged file list |
| [changelog](changelog.en.md) | `codex-fit-draft-changelog` | you need release notes from the history between versions | you need to explain one PR or draft a commit message |
| [commit](commit.en.md) | `codex-fit-draft-commit` | you want a message for staged changes | nothing is staged or you only need a precommit check |
| [perf](perf.en.md) | `codex-fit-review-performance` | you need to explain latency or extra queries using measurements | you need to read an existing EXPLAIN plan, set up monitoring or run a load test |
| [failed](failed.en.md) | `codex-fit-triage-test-failures` | you need to diagnose failures from a test report | you need to relate failures across CI jobs, check test gaps or trace a single exception |
| [deps](deps.en.md) | `codex-fit-plan-dependency-update` | you need to assess a package version change | you only need to identify the installed version |
| [config](config.en.md) | `codex-fit-compare-configs` | you need to compare settings in two JSON files or two XML files | the formats differ or only formatting matters |
| [api](api.en.md) | `codex-fit-check-api-compatibility` | you need to know whether an older client or caller will still work | only internal code changes and the contract stays the same |
| [conflicts](conflicts.en.md) | `codex-fit-resolve-conflicts-plan` | you need to decide what to preserve from each side of a conflict | you only need to compare branches or explain a regular diff |
| [similar](similar.en.md) | `codex-fit-find-duplicate-code` | you need to compare repeated logic across locations | you only need text matches or callers of one function |
| [pr](pr.en.md) | `codex-fit-draft-pr` | you need ready-to-paste text for one PR | you only need a diff explanation, release notes or review checklist |
| [report](report.en.md) | `codex-fit-read-coverage-report` | you need gaps in changed code from a coverage report | there is no report or you need to assess test assertions |
| [licenses](licenses.en.md) | `codex-fit-review-dependency-licenses` | you need license sources and gaps for specific package versions | you need to choose a project license or obtain a legal decision |
| [sql](sql.en.md) | `codex-fit-read-query-plan` | you need to explain an expensive SQL step in a supplied EXPLAIN plan | no plan is available or you need to trace repeated queries in application code |
| [todo](todo.en.md) | `codex-fit-triage-todos` | you need to decide which TODO, FIXME and HACK comments still describe real work | you just need literal matches or tasks from an issue tracker |
| [ci](ci.en.md) | `codex-fit-group-ci-errors` | you need to explain failures across multiple build or check jobs | you need to diagnose one test or just count errors in a log |
| [async](async.en.md) | `codex-fit-review-async` | the result may depend on the order in which operations finish | you only need timing data or the operations cannot overlap |
| [review](review.en.md) | `codex-fit-review-checklist` | you need checks for reviewing a specific patch | you only need a PR description or a staged file check |
| [task](task.en.md) | `codex-fit-check-task` | you need to clarify a feature or a large change before writing code | the change is routine or the goal, constraints and acceptance check are already clear |
| [handoff](handoff.en.md) | `codex-fit-prepare-handoff` | you need to resume unfinished work in another chat without copying the conversation | the task is finished or you are continuing in the same chat with current context |
| [parallel](parallel.en.md) | `codex-fit-plan-parallel-work` | several changes might be independent and you need an order for integrating them | the task is small, every step depends on the previous one or the order is already settled |
| [tune](tune.en.md) | `codex-fit-tune-parameters` | you keep adjusting the same setting and can compare the results in a repeatable scenario | the value is specified, the change is irreversible or a trial could affect live data or safety |
| [audit](audit.en.md) | `codex-fit-audit-features` | you need to verify promised behavior before delivery or handoff | the brief is still open, or you need a code review or test plan |
| [replay](replay.en.md) | `codex-fit-compare-replays` | a specific property of the output must survive a change | you are tuning a parameter or have not defined what to compare |

Only after approval to save, open the ID links for chosen skills. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Verify each copy and show the path, SHA-256, an example of using `$<name>` in a new chat and how to undo. On request, undo by removing only the new file with a matching hash.
