# Codex Fit v0.4.0 · Set up local Codex

**In a long chat or after context compaction**, first restate the goal, boundaries and approved items in two sentences. If instructions, a decision or a required rollback record are missing, pause edits and clarify what is missing.

**Checklist** — scope → review → plan and selection → record and apply → verify and return the record location.

**Report only** means steps 1–3 without writes, installs, tests or requests to apply the plan. For rollback, skip to the last section. Reply in my language. Do not copy this guide into persistent rules.

## 1. Choose the scope

If the scope or folder is unclear, ask before editing.

- **Global.** Only use my CODEX_HOME profile (usually ~/.codex). Use the first nonempty file, AGENTS.override.md then AGENTS.md. Otherwise suggest AGENTS.md. Check the user config.toml for integrations. Do not scan or change projects. Ask about my usual tasks if needed.
- **Project only.** Check rules from the root to the working folder, including overrides and fallback names. Use the active root file for project-wide rules. Consider .codex/config.toml only in trusted projects. Leave trust, my profile, PATH, shared packages and other projects untouched.
- **Both.** Separate plans, approvals and rollback by scope. Avoid duplicate rules. Explain dependencies and skip items whose prerequisites I did not approve.

## 2. Review the current setup

Check client, OS, architecture, shell, CPU, memory, disk and commands in the selected environment. Distinguish host, WSL, containers, SSH and cloud. Run `codex --version` there if allowed. Diagnostic reference — CLI 0.172.0-alpha.2 on Linux, 2026-12-21. If version, client or behavior differs or the version is unknown, check relevant features against local help and official OpenAI docs before edits. Skip unconfirmed options. Never change versions just to match.

Distinguish files on disk, visibility in this chat and successful use of rules, skills and MCP tools. Read settings selectively. Inspect project manifest names and extensions only. Skip links, dependencies and build output. Never run project code during review. Never expose secrets, personal paths, environment values or private endpoints. Do not send project data to third parties.

## 3. Show a plan before edits

Give three short points.

1. Where I will work and what I will leave alone.
2. What already exists and what I could verify.
3. What I propose, why, how to test it, where to store the record and how to undo it.

Consider existing search, parsers and tests first. Prefer one-off commands when memory is tight. Justify each install. Explain resource use, permissions and network access. For MCP, identify what runs, accessible files and data destinations. Defer connections with unclear boundaries.

Stop if no edits are needed or the request is report only. Otherwise propose a rollback method and wait for my choice.

## 4. Apply only approved items

Before edits, check a synthetic baseline. Verify rollback for every file and installation in each scope. Never store secrets, personal paths or a complete configuration.

- Normally create a private folder outside the project. In changes.md list the prompt version, scope, choices, relative paths, software versions and undo steps. Write initial hashes for all affected files to SHA256SUMS. Note absent files. Keep safe copies or reversible fragments.
- If the folder is unavailable, offer existing local version history with a verified restore point for every file. Use it only if selected. Never change permissions or hide backups in the project.
- Verify readability and coverage. If neither method works, leave settings untouched and show the proposed changes and undo steps in chat. If edits already started without a record, pause and report known changes and gaps. Never invent original hashes.

Respect existing rules and configuration managers. Avoid duplicates. Verify source, authenticity, version, compatibility and license before installing. Never run scripts from links. Do not elevate privileges, weaken sandboxing or approvals, change global Git hooks, enable paid APIs, start extra model sessions without permission, commit or publish anything.

## 5. Verify the result

Repeat the sample and check existing tools. Verify global settings in two empty folders with the same profile. A local setting should apply in the selected project and be absent in an unrelated test folder. On failure, reverse only the problematic edit.

If approved, check a fresh chat with a task that does not name the rule. Report unverified steps. Compare correctness, time, calls and output size. Compare token counts only with equivalent counters, task, model and settings. Avoid double-counting cache or reasoning. Otherwise say “Tokens were not measured.”

Update the record after each edit or undo. Keep initial and final hashes and cross-check the file list. For each scope give the folder path using a home variable or the restore point ID, verification steps and undo steps. If nothing changed, say so.

## Rollback on request

Confirm run and scope, check hashes and dependencies. Show a plan and wait for approval. Reverse only your edits. Preserve later changes, existing packages and shared dependencies. Avoid deletions if the record is missing or edits conflict. Recheck both folders and update the record.

**Before applying, state in chat** — 1. Scope. 2. What works. 3. Selected changes. Never ask twice. Require both approval and verified rollback. After changes give the rollback path or revision ID.
