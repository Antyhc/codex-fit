# Check the setup on your computer

[Quick start](../README.md) · [Standalone guide](../START.en.md) · [Offline builder](../Codex-Fit.html) · [Русский](check.md)

## Which rule did Codex see?

1. **On disk.** From a local copy run `python3 -I -B scripts/profile.py --global`. On Windows replace `python3` with `py -3`. Check Windows and WSL separately. The default check scans the profile, never starts Codex and skips projects. Python 3.11+ reads `config.toml`. Python 3.10 uses `tomli` if already available in isolated mode. Otherwise look for `requires_python_3_11`.
2. **In the CLI input.** If you trust the installed `codex` on PATH, run `python3 -I -B scripts/profile.py --global --probe-cli`. It runs `codex --version`, then `codex debug prompt-input` in a temporary directory. The CLI may write its own logs. The script does not invoke a model. It discards the raw output. For a manual comparison you can pipe the second command into `python3 -I -B /path/to/scripts/profile.py --global --prompt-stdin` from outside any repository. Keep raw JSON private.
3. **In a new chat.** With the same profile, ask for a task that should trigger the rule without naming it. Review the action history for manual file reads. If you already have a harmless required reply prefix, `--global --check-prefix` records a single observation in the report. The questions are in Russian. For a controlled comparison try the [two-chat check](session.md#english).

`candidate` comes from disk. A nonempty `AGENTS.override.md` can hide `AGENTS.md`. Compare `CODEX_HOME` across environments. `prompt_input: text_match` means the file text appeared inside an instruction block. It cannot establish where the text came from or what Desktop will do. If `cli_probe.version` is null, stop at the plan. If `prompt_unavailable` appears, the version alone does not establish that rules were loaded.

## Compare MCP registrations

From a neutral directory, substitute the path to your copy. Only use a trusted CLI.

```sh
codex mcp list --json | python3 -I -B "/path/to/codex-fit/scripts/profile.py" --global --mcp-stdin
```

Append `--check-mcp serena` to check one exact server name in the profile and CLI view. The summary hides names and command arguments. Keep the original JSON private. Confirm tool availability in the right client before relying on it.

<a id="rollback"></a>
## Undo a specific change

Before any edit, check how to undo each file change and installation. Require a private record outside the project for each scope, with `changes.md`, `SHA256SUMS` and the reversible parts of the change. Exclude secrets, full configs and personal paths. New files should be marked as previously absent. If the record cannot be verified, keep the files untouched. Ask for a redacted diff in chat.

After edits keep the folder path, then verify the initial and final hashes. If a copy or the current file differs, stop. For example, someone may have added a separate testing rule after setup. Compare the changes, agree on a new plan and remove only the approved paragraph. Never replace the file with a stale copy. Keep the original hashes and record the result. See the [worked example](../examples/rollback/changes.md).

Check the target project and an unrelated empty folder with the same profile. A project rule should stay local. An approved shared rule should apply in both. Opening a new model chat uses your account limits.
