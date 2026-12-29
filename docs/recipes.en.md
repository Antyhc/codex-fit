# Enable and remove recipes

[Русский](recipes.md) · [Home](../README.md)

Review the plan in Codex first. Pick **one** method below. Save recipes in your profile for all projects or use a project root for that project alone.

## From a terminal

Extract Codex Fit and open a terminal in its folder. Use Python 3.10+ (`py -3` also works on Windows). Choose one to three recipes.

[Logs](../recipes/logs.en.md) `logs` · [Search](../recipes/search.en.md) `search` · [Form](../recipes/form.en.md) `form` · [Callers](../recipes/calls.en.md) `calls` · [Before a commit](../recipes/precommit.en.md) `precommit`

```sh
python3 -I -B scripts/recipes.py plan --lang en --global logs search
```

- `plan` checks the destination without writing files. For one project, replace `--global` with `--project "path to project"`.
- To approve, replace `plan` with `enable`. This immediately creates `SKILL.md` and a `.codex-fit.json` receipt alongside it. It skips identical copies and stops on conflicts.
- To remove them, replace `enable` with `undo` and keep the same language, scope and selection. The script removes only its own unchanged copies with matching receipts.

## By hand or through chat

In the builder, expand **Got a plan? Save recipes in Codex**. Check the destination and selection. If you approve, send the follow-up in the same chat. Keep the undo details.

If copying by hand, confirm the recipe folder does not exist. Copy the [entire recipe file](../recipes/logs.en.md) to `~/.agents/skills/codex-fit-analyze-logs/SKILL.md` or to `.agents/skills/codex-fit-analyze-logs/SKILL.md` under the project root. Use the recipe’s `name` field for the folder name. Record the path, the fact that the file is new and its SHA-256.

**Undo without a script receipt.** Delete only the newly added `SKILL.md` if its path and SHA-256 match your original record. If the file changed or its origin is unclear, keep it and compare versions. Never delete the folder recursively.

## Check the result

In a fresh chat, ask `$codex-fit-analyze-logs` to analyze these three lines.

```text
ERROR E_IO
ERROR E_NET
ERROR E_IO
```

Expect three errors, E_IO twice on lines 1 and 3 and E_NET once on line 2. The summary should omit raw logs. Repeat without naming the recipe to check automatic selection.

**Windows.** Try the chat example above. The automated catalog test runs on a [disposable GitHub VM](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml). On a personal PC, it returns `windows_requires_disposable_runner` to protect your profile. This restriction applies only to the test.

**Linux and macOS.** To test Codex Fit itself, run `python3 -I -B scripts/check_recipes.py` with Git and Codex CLI. A result of `"discovery": "passed"` means the client found the expected recipes across two temporary projects and stopped listing them after undo. The test uses a disposable profile and makes no model calls.
