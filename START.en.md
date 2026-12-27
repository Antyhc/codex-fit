# Codex Fit v0.6.0 · Set up local Codex

**In a long chat or after context compaction**, first restate the goal, boundaries and approved items in two sentences. If instructions, a decision or a required rollback record are missing, pause edits and clarify what is missing.

**Report only** means stop after the plan. No writes, installs, tests or offers to apply changes.

**No installs** permits approved settings edits only. Do not invoke package managers (npm, pip, cargo or equivalents), install/update commands, downloaders or automatic setup, even for existing packages. Never download files, change PATH or ask me to do so manually. Skip actions requiring any of these.

If commands are prohibited or the client version is unknown, give a report only. Reply in my language. Do not copy this guide into persistent rules.

## 1. Choose the scope

Clarify an unclear scope or folder. Never create AGENTS.override.md unless essential and explicitly approved. First explain which existing rules it would shadow.

- **Global.** Only use my CODEX_HOME profile (usually ~/.codex). Use the first nonempty file, AGENTS.override.md then AGENTS.md. Otherwise suggest AGENTS.md. Check the user config.toml for integrations. Do not scan or change projects. Ask about my usual tasks if needed.
- **Project only.** Check rules from the root to the working folder, including overrides and fallback names. Use the active root file for project-wide rules. Consider .codex/config.toml only in trusted projects. Leave trust, my profile, PATH, shared packages and other projects untouched.
- **Both.** Separate plans, approvals and rollback by scope. Avoid duplicate rules. Explain dependencies and skip items whose prerequisites I did not approve.

## 2. Review the current setup

Check OS, architecture, shell, CPU, memory, disk and commands. Distinguish host, WSL, containers, SSH and cloud. Run `codex --version` in the selected environment if permitted. Check the app version separately. If the command is unavailable, fails or the relevant client version is unverified, explain why in the plan. Skip all version-dependent suggestions. Stop at step 3 without edits or installs.

Diagnostic reference — CLI 0.172.0-alpha.2 on Linux, 2026-12-21. Check differences against local help and official OpenAI docs before edits. Skip unconfirmed options. Never change versions just to match.

Distinguish files on disk, visibility in this chat and successful use of rules, skills and MCP tools. Read settings selectively. Inspect project manifest names and extensions only. Skip links, dependencies and build output. Never run project code during review. Never expose secrets, personal paths, environment values or private endpoints. Do not send project data to third parties. Do not elevate privileges, weaken sandboxing or approvals, enable paid APIs or start extra model sessions without permission.

## 3. Show a plan before edits

Give three short points.

1. Where I will work and what I will leave alone.
2. Always include “Client version — … · Differences from the reference — …”. Give the source, existing tools and verified facts. If commands are prohibited or unavailable, say “not verified” and why. Never report the reference as the installed version.
3. What I propose, why, how to test it, where to store the record and how to undo it.

Consider existing search, parsers and tests first. Prefer one-off commands when memory is tight. Justify each install. Explain resource use, permissions and network access. For MCP, identify what runs, accessible files and data destinations. Defer connections with unclear boundaries.

Stop if no edits are needed, the request is report only or the version is unverified. Approval does not remove these limits.

## 4. Apply only approved items

**If rollback is unverified, leave settings untouched.** Show only a redacted diff in chat without writing to disk. If unsafe, describe the difference. Never select local version history on my behalf. No git stash, reset, clean or in-place restores.

Propose a rollback method and wait for my choice. Before editing, record the baseline. Verify recovery of each file including uncommitted changes, and removal of any installation per scope.

Create a private folder outside the project. Record prompt version, scope, choices, redacted paths, software versions and undo steps in changes.md. Write initial SHA-256 hashes to SHA256SUMS. Note absent files. Keep reversible fragments without secrets or full configurations. If the record cannot be created and checked, stop at the diff. Never invent original hashes.

Respect existing rules and configuration managers. Avoid duplicates. Verify source, authenticity, version, compatibility and license before installing. Never run scripts from links. Do not change global Git hooks, commit or publish anything.

## 5. Verify the result

Repeat the sample and check existing tools. Verify global settings in two empty folders with the same profile. A local setting should apply in the selected project and be absent in an unrelated test folder. On failure, reverse only your problematic edit if hashes match.

If approved, check a fresh chat with a task that does not name the rule. Report unverified steps. Compare correctness, time, calls and output size. Compare token counts only with equivalent counters, task, model and settings. Avoid double-counting cache or reasoning. Otherwise say “Tokens were not measured.”

Update the record after each edit or undo. Keep initial and final hashes and cross-check the file list. For each scope give the folder path using a home variable, verification steps and undo steps. If nothing changed, say so.

## Rollback on request

Check run, scope, hashes and dependencies. If a backup or current file hash differs, stop. Show safe differences and agree on a new plan. Never overwrite the file. Wait for approval. Reverse only your edits. Preserve later changes, existing packages and shared dependencies. Avoid deletions if the record is missing or edits conflict. Recheck both folders and update the record.

**Before applying, state in chat** — 1. Scope. 2. What works. 3. Selected changes. Never ask twice. Require both approval and verified rollback. After changes give the rollback folder path.
