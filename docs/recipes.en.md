# Save recipes as Codex skills

[Русский](recipes.md) · [Home](../README.md)

Choose one method. If you already have a plan from [Codex Fit](https://codex-fit.aheadiguana64.chatgpt.site/#en), continue in the same chat. No terminal needed.

## Through chat

1. Under **Save as skills**, select **Choose skills**. Check only the recipes you want to keep.
2. Open **Review the follow-up**. Check the names and paths. If you approve creating the files, select **Copy the follow-up** and send it in the chat with your plan.
3. Keep the new files’ paths and SHA-256 hashes for undo. [Test the skill](#check) in a fresh chat.

## Where the skill goes

The log recipe uses the folder `codex-fit-analyze-logs`. The folder name always matches the `name` field at the top of the recipe.

| Choice | File path |
|---|---|
| All projects | `~/.agents/skills/codex-fit-analyze-logs/SKILL.md` |
| One project | `.agents/skills/codex-fit-analyze-logs/SKILL.md` relative to the project root |

`~` stands for your home folder, usually `%USERPROFILE%` on Windows. Pick one scope to avoid duplicate skill names.

## How to call a skill

Type the name starting with `$` in Codex chat, followed by your task. For example, `$codex-fit-analyze-logs Find frequent errors in app.log`.

| Recipe | Script key | In Codex chat |
|---|---|---|
| [Logs](../recipes/logs.en.md) | `logs` | `$codex-fit-analyze-logs` |
| [Code search](../recipes/search.en.md) | `search` | `$codex-fit-search-code` |
| [Form](../recipes/form.en.md) | `form` | `$codex-fit-test-form` |
| [Call sites](../recipes/calls.en.md) | `calls` | `$codex-fit-find-callers` |
| [Before a commit](../recipes/precommit.en.md) | `precommit` | `$codex-fit-precommit` |
| [Stack trace](../recipes/trace.en.md) | `trace` | `$codex-fit-debug-stacktrace` |
| [Test coverage for a change](../recipes/coverage.en.md) | `coverage` | `$codex-fit-check-test-coverage` |

Codex can choose skills automatically. Starting with 0.176.0, [Codex CLI](https://developers.openai.com/codex/skills/) lists names and paths without descriptions by default. If you need a specific skill, call it by name.

## From a terminal

Extract the [ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) and open a terminal in the Codex Fit folder. Use Python 3.10+ with no extra packages. On Windows, replace `python3` with `py -3`.

Choose a scope and run `plan` first. It writes no files. It shows the path, how to call the skill and the commands to save and undo. Replace `logs` with up to three space-separated recipe keys.

### All projects

```sh
python3 -I -B scripts/recipes.py plan --lang en --global logs
```

<details>
<summary>How to save this skill and undo if needed</summary>

Save after reviewing the plan

```sh
python3 -I -B scripts/recipes.py enable --lang en --global logs
```

Undo only if you want to remove this skill

```sh
python3 -I -B scripts/recipes.py undo --lang en --global logs
```

</details>

### One project

In every command, replace `"/path/to/project"` with the absolute path to the project root.

```sh
python3 -I -B scripts/recipes.py plan --lang en --project "/path/to/project" logs
```

<details>
<summary>How to save this skill and undo if needed</summary>

Save after reviewing the plan

```sh
python3 -I -B scripts/recipes.py enable --lang en --project "/path/to/project" logs
```

Undo only if you want to remove this skill

```sh
python3 -I -B scripts/recipes.py undo --lang en --project "/path/to/project" logs
```

</details>

`enable` creates a new `SKILL.md` with a `.codex-fit.json` receipt beside it. The script skips identical copies and stops on conflicts.

**Use the undo command printed by `enable`.** It includes only new copies. `undo` checks the receipt and file integrity. For a project, supply the same path again.

## Manual copy and undo without a script

If the skill folder doesn’t exist yet, copy the complete recipe into its `SKILL.md`, including the first lines between `---`. Record the path and SHA-256 hash of the new file.

**Undo after chat or manual setup.** Delete only the newly created `SKILL.md` if its path and SHA-256 match your original record. If the file changed or its origin is unclear, keep it and compare versions. Never delete the entire folder.

<a id="check"></a>
## Verify the result

Paste this into a fresh Codex chat in the selected scope.

```text
$codex-fit-analyze-logs Count the errors in these three lines.
ERROR E_IO
ERROR E_NET
ERROR E_IO
```

Expect three errors, E_IO twice on lines 1 and 3 and E_NET once on line 2. The summary should omit the raw log. To test automatic selection, repeat in another fresh chat without naming the skill.

**Windows.** Try the chat example above. The automated catalog test runs on a [disposable GitHub VM](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml). On a personal PC, it returns `windows_requires_disposable_runner` to protect your profile. This restriction applies only to the test.

**Linux and macOS.** To test Codex Fit itself, run `python3 -I -B scripts/check_recipes.py` with Git and Codex CLI. A result of `"discovery": "passed"` means the client found the expected recipes across two temporary projects and stopped listing them after undo. The test uses a disposable profile and makes no model calls.
