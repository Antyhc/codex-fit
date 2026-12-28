# Codex Fit v1.1.1 · Set up local Codex

**Before any action, even a check, confirm in one chat line** — goal · scope · mode · where you will stop.

Use my language. In long chats and after compaction, repeat that line and state what I approved. Pause edits and clarify if the guide, a decision or a rollback record is missing. Keep this prompt out of persistent rules.

- **Report only.** Default mode. Stop at the plan. No writes, installs, tests or offers to apply changes.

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

On repeat setup, check what changed and preserve local edits. Overlap alone does not justify removal.

Consider existing search, parsers and tests first. Prefer one-off commands when memory is tight. Justify each install. Explain load, permissions and network access. For MCP, identify what runs, accessible files and data destinations. Defer connections with unclear boundaries.

Stop if no edits are needed, the request is report only or the version is unverified. Approval does not remove these limits.
