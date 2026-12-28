# Check the setup on your computer

[Quick start](../README.md) · [Standalone guide](../START.en.md) · [Download ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) · [Русский](check.md)

The first prompt asks for **Report only**. Check the chat history for unexpected actions. After you separately approve and apply a change, try the same task in your project and in another folder.

- **My profile** — the rule should apply in both folders.
- **One project** — the rule should apply only in the selected project.
- **Profile and project** — check each rule separately.

Updating Codex? [Take a snapshot first](maintenance.md#english). For a teammate use the [separate preferences file](maintenance.md#sharing). If you have two runs, [compare token usage](usage.md#english).

## Which rule did Codex see?

Start with `next_check`. Its `source` points to a field in the report, `why` explains the suggestion and `check` describes a single next step. The script prints advice in Russian and uses stable English IDs. Review `warnings` for other findings.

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

`codex.mcp_comparison` flags a different registration count (`counts_differ`) or a different status for the requested name (`server_differs`). Matching totals (`same_counts`) cannot prove the same servers are available. Missing or unreadable sources leave the comparison `not_requested` or `inconclusive`.

<a id="project"></a>
## Check one project

From the downloaded repository run `python3 -I -B scripts/profile.py "/path/to/project"`. Use `py -3` in place of `python3` on Windows. Choose a direct path without links or `..`, outside the drive root and distinct from your home folder. This mode skips the user profile. The default scan reads only names and metadata, up to 2,500 entries and four levels below the selected folder. Check `partial` for incomplete scans. The two entries under `root_rule_files` describe file presence only, without checking contents, ancestors or chat behavior.

For Node projects you can **opt in** to a local read of the selected folder's `package.json`.

```sh
python3 -I -B scripts/profile.py --package-json "/path/to/project"
```

The script parses that one file locally (up to 1 MiB). It checks known entries in `dependencies`, `devDependencies` and `scripts`. The output contains categories and standard script labels only (`test`, `test:unit`, `test:e2e`, `build`, `lint`). It never runs those scripts or prints their values, private names or paths. A declaration gives no evidence that a package works.

Look at `web_context.evidence` and `web_context.kind`. A server dependency or OpenAPI filename suggests checking API responses. A UI dependency or a Vue/Svelte component suggests a form check. For `mixed`, choose the layer to test. TypeScript alone leaves the kind `unknown`. Treat this as a hint. An API spec could also belong to a client. In a monorepo select one application. If a manifest is skipped, check `web_context.package_json.status`.

<a id="rollback"></a>
## Undo a specific change

Before any edit, check how to undo each file change and installation. Require a private record outside the project for each scope, with `changes.md`, `SHA256SUMS` and the reversible parts of the change. Exclude secrets, full configs and personal paths. New files should be marked as previously absent. If the record cannot be verified, keep the files untouched. Ask for a redacted diff in chat.

After edits keep the folder path, then verify the initial and final hashes. If a copy or the current file differs, stop. For example, someone may have added a separate testing rule after setup. Compare the changes, agree on a new plan and remove only the approved paragraph. Never replace the file with a stale copy. Keep the original hashes and record the result. See the [worked example](../examples/rollback/changes.md).

Check the target project and an unrelated empty folder with the same profile. A project rule should stay local. An approved shared rule should apply in both. Opening a new model chat uses your account limits.
