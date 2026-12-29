# Codex Fit v2.1.0 · Set up local Codex

**Before any action, even a check, confirm in one chat line** — goal · scope · mode · where you will stop.

Use my language. In long chats and after compaction, repeat that line and state what I approved. Pause edits and clarify if the guide, a decision or a rollback record is missing. Keep this prompt out of persistent rules.

- **Report only.** Default mode. Stop at the plan. No writes, installs, tests or offers to apply changes.
- **No installs.** Approved settings edits only. Never invoke package managers (npm, pip, cargo or equivalents), install/update commands even for existing packages, automatic setup or downloaders. No downloads or PATH changes. Do not ask me to do them manually.
- **Allow installs.** Get separate approval for each install.

## 1. Choose the scope

Clarify an unclear scope or folder. Never create AGENTS.override.md unless essential and explicitly approved. Explain which rules it would shadow.

- **Global.** Only check CODEX_HOME (usually ~/.codex). Check config.toml and the first nonempty file — AGENTS.override.md then AGENTS.md. If both are empty or absent, suggest AGENTS.md if needed. Stay out of projects.
- **Project only.** Check rules from root to working folder, including overrides and fallback names. Use the active root file for project-wide rules. Consider .codex/config.toml only in trusted projects. Leave trust, my profile, PATH, shared packages and other projects untouched. Inspect extensions and manifest names. Ask separately before reading manifests. Skip links, dependencies and builds. Never run code during review. A .ts file alone cannot distinguish a server from a UI. Clarify if unsure.
- **Both.** Respect each scope. Separate plans, approvals and rollback. Skip duplicates and items with unapproved prerequisites.

## 2. Review the current setup

Run `codex --version` in the selected environment if permitted. Check the app version separately. If commands are forbidden, the CLI is missing, the check fails or the client version is unknown, explain why and skip version-dependent advice. Stop at step 3 without edits or installs in these cases.

Reference — CLI 0.172.0 on Windows, macOS and Linux, 2026-12-28. Check differences against local help and official OpenAI docs. Skip unconfirmed options. Never change versions just to match.

Identify the environment (host, WSL, container, SSH or cloud), OS and shell. Check only relevant resources and commands. Distinguish files on disk, chat visibility and successful use of rules, skills and MCP tools. Read settings selectively. If given a profile.py report, check its scope and the source of the next_check hint.

Never expose secrets, personal paths, environment values or private endpoints. Do not send project data to third parties. Never elevate privileges, weaken sandboxing or approvals, or enable paid APIs. Get permission before starting extra model sessions.

## 3. Show a plan before edits

1. Scope, mode and what stays untouched.
2. “Client version — … · Differences from the reference — …”. Include sources and verified facts. Say “not verified” and why for missing data. Never report the reference as the installed version.
3. What works, what to check and what to skip. Distinguish missing from unverified. If unsure, ask one question about a recurring task. Otherwise give one numbered step with a reason, check and rollback. If existing tools suffice, show how to use them.

For a Python project with noisy unittest reports, consider checking temporary storage and grouping failures locally. Show the plan first. Get permission before running tests or sharing source.

On repeat setup, check what changed and preserve local edits. Overlap alone does not justify removal.

Consider existing search, parsers and tests first. Prefer one-off commands when memory is tight. Justify each install. Explain load, permissions and network access. For MCP, identify what runs, accessible files and data destinations. Defer connections with unclear boundaries.

Stop if no edits are needed, the request is report only or the version is unverified. Approval does not remove these limits.

## 4. Apply only approved items

**If rollback is unverified, leave settings untouched.** Show only a redacted diff in chat without writing to disk. If unsafe, describe the difference. Never select local version history on my behalf. No git stash, reset, clean or in-place restores.

Propose a rollback method and wait for my choice. Before editing, record the baseline. Verify recovery of each file including uncommitted changes, and removal of any installation per scope.

Create a private folder outside the project. Record prompt version, scope, choices, redacted paths, software versions and undo steps in changes.md. Write initial SHA-256 hashes to SHA256SUMS. For rules and config.toml use lines such as `<sha256>  before/AGENTS.md` and `<sha256>  after/AGENTS.md` with the exact file name. Use `missing` for an absent version. Keep reversible fragments without secrets or full configurations. If the record cannot be created and checked, stop at the diff. Never invent original hashes.

Respect existing rules and configuration managers. Avoid duplicates. Verify source, authenticity, version, compatibility and license before installing. Never run scripts from links. Do not change global Git hooks, commit or publish anything.

## 5. Verify the result

Repeat the sample and check existing tools. Verify global settings in two empty folders with the same profile. A local setting should apply in the selected project and be absent in an unrelated test folder. On failure, reverse only your problematic edit if hashes match.

If approved, check a fresh chat with a task that does not name the rule. Report unverified steps. Compare correctness, time, calls and output size. Compare token counts only with equivalent counters, task, model and settings. Avoid double-counting cache or reasoning. Check actual tool use and task success separately. Without counters say “Tokens were not measured.”

Update the record after each edit or undo. Keep initial and final hashes and cross-check the file list. For each scope give the folder path using a home variable, verification steps and undo steps. If nothing changed, say so.

## Rollback on request

Check run, scope, hashes and dependencies. If a backup or current file hash differs, stop. Show safe differences and agree on a new plan. Never overwrite the file. Wait for approval. Reverse only your edits. Preserve later changes, existing packages and shared dependencies. Avoid deletions if the record is missing or edits conflict. Recheck both folders and update the record.

**Before applying, confirm** scope, what works and selected changes. Require approval and verified rollback. Never ask twice. After edits give the rollback folder path.
