# Save recipes as Codex skills

[Русский](recipes.md) · [Home](../README.md)

**First visit?** [Copy the prompt](../README.md#start). Codex picks skills and tools for your tasks. Review the plan, then approve all recommended skills in one reply or choose a subset.

**Already picked a skill?** The [Codex Fit script](#terminal) shows paths and an undo command for English or Russian copies. English copies also support [`npx skills`](#npx) and [`$skill-installer`](#skill-installer).

[Game Development](#game-development) · [Optional helpers](#helpers) · [Other installers](#installers) · [Check for changes](#updates) · [Update selected skills](#update) · [Verify](#check)

> [!WARNING]
> Make sure you trust the source and the installer. Read each selected `SKILL.md` and check the destination. Even `npx skills add … --list` can download and run third-party software.

## Start in a new Codex chat

1. Paste the prompt from the [README](../README.md#start) or [website](https://codex-fit.aheadiguana64.chatgpt.site/#en) into a new local chat. Codex should first compare your profile with the [catalog](../recipes/README.md) without making changes. Keep keys and configuration contents private.
2. If Codex asks, describe a frequent task. Review the plan. It can include all 33 skills if each is useful. If you already have what you need, there may be none.
3. To approve the entire set, reply in the same chat with “Install all recommended skills for all projects.” To choose a subset, give the item numbers. Keep the new paths and SHA-256 hashes for undo. [Test the skills](#check) in a fresh chat.

**An external tool** needs its own approval. First check its name, official source, file and network access, and how to verify and remove it. Approving a skill covers only its file. Review any linked scripts before running them.

<a id="game-development"></a>
## Game Development for a game or map editor

Paste the [Game Development profile](../recipes/profiles/game-development.md) into a Codex chat and add your task. For example, “I am changing the island generator. How can I check that the same inputs still produce the old maps?” Expect a suggestion for `replay` and an explanation of what to compare. Skip it if you already have an equivalent.

In the [offline interface](../Codex-Fit.html), **Game Development** selects four skills to assess. Use `task` to clarify requirements, `tune` to balance parameters, `replay` to compare runs and `audit` to check the result against requirements. Codex can recommend any or all four. Selecting the profile installs nothing.

From a downloaded copy, print the same shortlist offline without a model call.

```sh
python3 -I -B tools/recipes.py catalog --lang en --profile game-development
```

On Windows use `py -3` in place of `python3`. Only `catalog` accepts `--profile`. It never installs skills or changes settings. For one-off use, paste a recipe into chat. To install, preview the selected IDs in a [plan](#terminal).

For a replay, supply the inputs and observations. For an audit, provide the requirements and evidence. These skills do not launch the game or count a skipped check as a pass.

## If Codex can’t open GitHub

Open the downloaded [Codex-Fit.html](../Codex-Fit.html) in your browser or use the [manual picker online](https://codex-fit.aheadiguana64.chatgpt.site/#en-recipes). The HTML file includes all 33 skills in English and Russian.

1. Pick skills and a scope. **Select all 33** includes every instruction file, making the prompt longer. Select **Copy prompt** and send it in a new Codex chat.
2. Review the plan. In step 3, open **Choose skills** and check the entire set or individual items. Open **Review the follow-up** and check the names and paths.
3. If you approve creating the files, select **Copy the follow-up** and send it in the same chat. Keep the paths and SHA-256 hashes for undo.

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
| [Logs](../skills/codex-fit-analyze-logs/SKILL.md) | `logs` | `$codex-fit-analyze-logs` |
| [Code search](../skills/codex-fit-search-code/SKILL.md) | `search` | `$codex-fit-search-code` |
| [Form](../skills/codex-fit-test-form/SKILL.md) | `form` | `$codex-fit-test-form` |
| [Call sites](../skills/codex-fit-find-callers/SKILL.md) | `calls` | `$codex-fit-find-callers` |
| [Before a commit](../skills/codex-fit-precommit/SKILL.md) | `precommit` | `$codex-fit-precommit` |
| [Stack trace](../skills/codex-fit-debug-stacktrace/SKILL.md) | `trace` | `$codex-fit-debug-stacktrace` |
| [Test coverage for a change](../skills/codex-fit-check-test-coverage/SKILL.md) | `coverage` | `$codex-fit-check-test-coverage` |
| [Explain a diff or PR](../skills/codex-fit-explain-diff/SKILL.md) | `diff` | `$codex-fit-explain-diff` |
| [Unused code](../skills/codex-fit-find-unused-code/SKILL.md) | `unused` | `$codex-fit-find-unused-code` |
| [Diff safety check](../skills/codex-fit-check-diff-safety/SKILL.md) | `secrets` | `$codex-fit-check-diff-safety` |
| [Draft a changelog](../skills/codex-fit-draft-changelog/SKILL.md) | `changelog` | `$codex-fit-draft-changelog` |
| [Draft a commit message](../skills/codex-fit-draft-commit/SKILL.md) | `commit` | `$codex-fit-draft-commit` |
| [Performance review](../skills/codex-fit-review-performance/SKILL.md) | `perf` | `$codex-fit-review-performance` |
| [Why tests failed](../skills/codex-fit-triage-test-failures/SKILL.md) | `failed` | `$codex-fit-triage-test-failures` |
| [Dependency upgrade plan](../skills/codex-fit-plan-dependency-update/SKILL.md) | `deps` | `$codex-fit-plan-dependency-update` |
| [Compare JSON or XML](../skills/codex-fit-compare-configs/SKILL.md) | `config` | `$codex-fit-compare-configs` |
| [API compatibility](../skills/codex-fit-check-api-compatibility/SKILL.md) | `api` | `$codex-fit-check-api-compatibility` |
| [Git conflict plan](../skills/codex-fit-resolve-conflicts-plan/SKILL.md) | `conflicts` | `$codex-fit-resolve-conflicts-plan` |
| [Similar code](../skills/codex-fit-find-duplicate-code/SKILL.md) | `similar` | `$codex-fit-find-duplicate-code` |
| [PR description](../skills/codex-fit-draft-pr/SKILL.md) | `pr` | `$codex-fit-draft-pr` |
| [Coverage report](../skills/codex-fit-read-coverage-report/SKILL.md) | `report` | `$codex-fit-read-coverage-report` |
| [Dependency licenses](../skills/codex-fit-review-dependency-licenses/SKILL.md) | `licenses` | `$codex-fit-review-dependency-licenses` |
| [SQL query plan](../skills/codex-fit-read-query-plan/SKILL.md) | `sql` | `$codex-fit-read-query-plan` |
| [TODOs in code](../skills/codex-fit-triage-todos/SKILL.md) | `todo` | `$codex-fit-triage-todos` |
| [CI failure groups](../skills/codex-fit-group-ci-errors/SKILL.md) | `ci` | `$codex-fit-group-ci-errors` |
| [Async code](../skills/codex-fit-review-async/SKILL.md) | `async` | `$codex-fit-review-async` |
| [Review checklist](../skills/codex-fit-review-checklist/SKILL.md) | `review` | `$codex-fit-review-checklist` |
| [Task Check](../skills/codex-fit-check-task/SKILL.md) | `task` | `$codex-fit-check-task` |
| [Session Handoff](../skills/codex-fit-prepare-handoff/SKILL.md) | `handoff` | `$codex-fit-prepare-handoff` |
| [Parallel Plan](../skills/codex-fit-plan-parallel-work/SKILL.md) | `parallel` | `$codex-fit-plan-parallel-work` |
| [Parameter Tuning](../skills/codex-fit-tune-parameters/SKILL.md) | `tune` | `$codex-fit-tune-parameters` |
| [Feature Audit](../skills/codex-fit-audit-features/SKILL.md) | `audit` | `$codex-fit-audit-features` |
| [Regression Replay](../skills/codex-fit-compare-replays/SKILL.md) | `replay` | `$codex-fit-compare-replays` |

Codex can choose skills automatically. Starting with 0.176.0, [Codex CLI](https://developers.openai.com/codex/skills/) lists names and paths without descriptions by default. If you need a specific skill, call it by name.

<a id="helpers"></a>
## Get a compact summary

To [prepare a question before opening chat](prepare.md#english), use `tools/prepare.py` from the full checkout. It hides paths and error codes by default. It is separate from the skill installer.

The default installer saves just instructions and an undo receipt. Three optional Python 3.10+ scripts produce compact JSON. Review the script you pick and approve execution separately. It inherits the caller’s permissions.

| Script and arguments | What it returns |
|---|---|
| [logs.py](../tools/logs.py) `app.jsonl` | UTF-8 JSONL records with `level` equal to `ERROR`. Up to five `code` values and three line numbers per code. Check `invalid` for unusable records. |
| [search.py](../tools/search.py) `retry.limit src` | Count of lines with a case-sensitive literal match and first line per file for up to five files. Only Git-tracked UTF-8 text files in the working tree. |
| [precommit.py](../tools/precommit.py) without arguments | Up to ten entries per list. Staged, unstaged and untracked files, plus added staged lines ending in spaces or tabs. Check secrets separately. |

**Run once without installing.** From your project root, choose one command. Substitute the path to your [extracted copy](#terminal) and a file inside the project. Both Git scripts need a regular `.git` directory. The precommit check stops on conflicts or local Git filters. Use a trusted project and Git executable. The check reports renames as deletion and addition. Review paths and error codes before sharing. The `omitted` count shows how many codes, files or entries were left out of the summary.

- Windows PowerShell · `py -3 -I -B "C:\codex-fit\tools\logs.py" app.jsonl`
- Linux and macOS · `python3 -I -B "$HOME/codex-fit/tools/logs.py" app.jsonl`

**Save alongside a skill.** Preview the plan from the Codex Fit folder. With `--with-tools`, choose only `logs`, `search` or `precommit`, individually or together. On Windows replace `python3` with `py -3`. For one project replace `--global` with `--project "/path/to/project"`.

```sh
python3 -I -B tools/recipes.py plan --lang en --global --with-tools logs
```

Check the source, paths and SHA-256 hashes. If you agree, run `python3 -I -B tools/recipes.py enable --lang en --global --with-tools logs`. You’ll find `~/.agents/skills/codex-fit-analyze-logs/summary.py` alongside `SKILL.md`. The installer never runs it. If the folder exists, [compare versions](#updates) first.

<a id="terminal"></a>
## From a terminal

Extract the [ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) and open a terminal in the Codex Fit folder. Use Python 3.10+ with no extra packages. On Windows, replace `python3` with `py -3`.

Run `catalog` to see when each recipe fits and when to skip it. This works offline and leaves your profile untouched.

```sh
python3 -I -B tools/recipes.py catalog --lang en
```

Choose a scope and run `plan`. It writes no files. The plan shows each skill’s expected result, an example request, paths to new and existing files and commands to install or undo new copies.

Replace `logs` with any number of distinct space-separated skill IDs, up to all 33. For example, preview Game Development with `python3 -I -B tools/recipes.py plan --lang en --global task tune replay audit`.

### All projects

```sh
python3 -I -B tools/recipes.py plan --lang en --global logs
```

<details>
<summary>How to save this skill and undo if needed</summary>

Save after reviewing the plan

```sh
python3 -I -B tools/recipes.py enable --lang en --global logs
```

Undo only if you want to remove this skill

```sh
python3 -I -B tools/recipes.py undo --lang en --global logs
```

</details>

### One project

In every command, replace `"/path/to/project"` with the absolute path to the project root.

```sh
python3 -I -B tools/recipes.py plan --lang en --project "/path/to/project" logs
```

<details>
<summary>How to save this skill and undo if needed</summary>

Save after reviewing the plan

```sh
python3 -I -B tools/recipes.py enable --lang en --project "/path/to/project" logs
```

Undo only if you want to remove this skill

```sh
python3 -I -B tools/recipes.py undo --lang en --project "/path/to/project" logs
```

</details>

`enable` creates a new `SKILL.md` with a `.codex-fit.json` receipt beside it. The script skips identical copies and stops on conflicts.

**Use the undo command printed by `enable`.** It includes only new copies. `undo` checks the receipt and file integrity. For a project, supply the same path again.

<a id="legacy-commands"></a>
### Commands saved from v2.4.1

Replace `scripts/` with `tools/` in saved commands. For example, change `python3 -I -B scripts/recipes.py` to `python3 -I -B tools/recipes.py` and keep the same arguments. Existing `tools/` commands still work.

To keep the old commands unchanged, run this command once in each new checkout.

```sh
python3 -I -B tools/sync_prompts.py --legacy-commands enable
```

This creates only Python and Node.js launchers and their `.gitignore` in the local `scripts/` directory. It leaves the Codex profile and installed skills untouched. To remove the launchers, replace `enable` with `undo`. Either operation stops if it finds unrelated or edited files. Extract new ZIPs into a fresh directory.

Replace direct links to `recipes/<id>.en.md` with the English source links in the [catalog](../recipes/README.md). For example, `logs` now links to [SKILL.md](../skills/codex-fit-analyze-logs/SKILL.md). Russian files and installation paths are unchanged.

<a id="installers"></a>
## Install with `npx skills` or `$skill-installer`

Both options use the English [`skills/<name>/SKILL.md`](../skills/codex-fit-analyze-logs/SKILL.md) from GitHub. For Russian, use the [script](#terminal) with `--lang ru`. Pick one method. The `recipes.py undo` command only handles copies with its own receipt.

<a id="npx"></a>
### `npx skills` in a terminal

Even listing skills can make `npx` download and run the [third-party skills CLI](https://github.com/vercel-labs/skills). Check the source and Node.js requirements first. If you trust the CLI, open a terminal at the project root and list the available skills.

```sh
npx skills add Antyhc/codex-fit --list
```

If you chose log analysis, install just that skill for Codex. Add `-g` for all projects. Check the name and scope before running the command. Some environments install immediately.

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs -a codex
```

If you chose **both log analysis and PR drafting**, use this command instead. It names both skills explicitly.

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs --skill codex-fit-draft-pr -a codex
```

Check the names, destination paths and scope. Stop if extra skills appear or the targets contain unrelated files. After installation check the actual `SKILL.md` paths and any changes to `skills-lock.json`.

Before removing a skill, check that you installed this copy with `npx` and it is unchanged. Run `npx skills remove codex-fit-analyze-logs -a codex` in the same project. If you installed with `-g`, use it for removal too.

<a id="skill-installer"></a>
### `$skill-installer` in Codex chat

If your chat has the [OpenAI installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md), send this only after choosing the skill and reading its contents. This installs the skill in your profile.

```text
$skill-installer install https://github.com/Antyhc/codex-fit/tree/main/skills/codex-fit-analyze-logs
```

Record the new file’s path and SHA-256 hash. The installer uses `$CODEX_HOME/skills/`, usually `~/.codex/skills/`. Restart Codex. For undo, follow the manual removal steps below.

## Manual copy and undo without a script

If the skill folder doesn’t exist yet, copy the complete recipe into its `SKILL.md`, including the first lines between `---`. Record the path and SHA-256 hash of the new file.

**Undo after chat or manual setup.** Delete only the newly created `SKILL.md` if its path and SHA-256 match your original record. If the file changed or its origin is unclear, keep it and compare versions. Never delete the entire folder.

<a id="updates"></a>
## What changed in my skills?

Open a terminal in a [fresh copy of Codex Fit](#terminal). Pick one command. It compares installed skills with this checkout without downloading anything, writing files or calling a model.

**All projects**

```sh
python3 -I -B tools/recipes.py updates --lang en --global
```

**One project** · Substitute the project path.

```sh
python3 -I -B tools/recipes.py updates --lang en --project "/path/to/project"
```

| Result | Next step |
|---|---|
| Matches | The files are identical. |
| Different | Add `--diff logs` to the same command, replacing `logs` with your skill ID. Confirm the checkout is newer before updating. |
| No receipt | For a chat install, add `--diff logs --sha256 SHA256`. Replace `SHA256` with the hash you saved **at installation** and set `--lang` to the skill’s language. Without a saved hash, compare files manually. |
| Check failed | A file may be edited, moved or linked. Keep the existing files, investigate manually and avoid `undo`. |

**Example preview** · Lines starting with `-` show the old text. Lines starting with `+` show the proposed text. Previewing leaves the skill untouched.

```sh
python3 -I -B tools/recipes.py updates --lang en --global --diff logs
```

The check only looks for known skills under `.agents/skills/` in the chosen scope. It detects the language of copies with a `.codex-fit.json` receipt. Compare `$skill-installer` copies under `$CODEX_HOME/skills/` separately.

For a [skill with a helper](#helpers), `updates --diff logs` checks both files against the receipt and shows differences from the new copy. `undo` removes both files and the receipt only after verification. Omit `--with-tools` from both commands. When reinstalling, include the flag in `plan` and `enable` only if you still want the script.

<a id="update"></a>
## Update selected skills

**Compare versions first.** Pick one skill and review the new file from a trusted revision. Check the name, language, scope and actual path. If the copy has local edits, is a link or has an unclear origin, stop and inspect the differences. Back up the entire skill folder, including hidden files, outside all skill directories.

- **Codex Fit script.** It never overwrites files. If you have the original `.codex-fit.json`, run `undo` for just that ID with the original language and scope. From the new checkout, run `plan` with the same arguments. Check the path before confirming your choice with `enable`.
- **Chat, manual copy or `$skill-installer`.** Check the old SHA-256 against the installation record. If it matches, you can manually replace just the selected `SKILL.md` with the reviewed file. Record the new SHA-256 and path. Avoid installing a second copy elsewhere.
- **`npx skills`.** Back up any lockfile too. [Update by name](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-update) in the original scope. For example, `npx skills update -p codex-fit-analyze-logs` updates log analysis in the current project. For a global copy, replace `-p` with `-g`. Always specify the skill name.

Restart Codex and [test the skill](#check) in a fresh chat. To roll back, check for edits since the update first. Restore only that copy at the original path and its associated records, preserving unrelated changes.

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

**Linux and macOS.** To test Codex Fit itself, run `python3 -I -B tools/check_recipes.py` with Git and Codex CLI. A result of `"discovery": "passed"` means the client found the expected recipes across two temporary projects and stopped listing them after undo. The test uses a disposable profile and makes no model calls.
