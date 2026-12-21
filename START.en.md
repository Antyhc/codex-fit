# Codex Fit v0.3.0 · Set up local Codex

**In a long chat or after context compaction**, first restate the goal, boundaries and approved items in two sentences. If instructions, a decision or a required rollback record are missing, pause edits and clarify what is missing.

**Checklist** — scope → review → plan and selection → record and apply → verify and return the record location.

**Report only** means steps 1–3 without writes, installs, tests or requests to apply the plan. For rollback, skip to the last section. Reply in my language. Do not copy this guide into persistent rules.

## 1. Choose the scope

If the scope or folder is unclear, ask before editing.

- **Global.** Only use my CODEX_HOME profile (usually ~/.codex). Use the first nonempty file, AGENTS.override.md then AGENTS.md. Otherwise suggest AGENTS.md. Check the user config.toml for integrations. Do not scan or change projects. Ask about my usual tasks if needed.
- **Project only.** Check rules from the root to the working folder, including overrides and fallback names. Use the active root file for project-wide rules. Consider .codex/config.toml only in trusted projects. Leave trust, my profile, PATH, shared packages and other projects untouched.
- **Both.** Separate plans, approvals and rollback by scope. Avoid duplicate rules. Explain dependencies and skip items whose prerequisites I did not approve.

## 2. Review the current setup

Identify the Codex client and version, OS, architecture, shell, CPUs, memory, disk and commands. Distinguish host, WSL, containers, SSH and cloud sessions. Only change the selected environment. Check uncertain settings against local help and official docs. Skip unconfirmed options.

Distinguish files on disk, visibility in this chat and successful use of rules, skills and MCP tools. Read settings selectively. Inspect project manifest names and extensions only. Skip links, dependencies and build output. Never run project code during review. Never expose secrets, personal paths, environment values or private endpoints. Do not send project data to third parties.

## 3. Show a plan before edits

Give three short points.

1. Where I will work and what I will leave alone.
2. What already exists and what I could verify.
3. What I propose, why, how to test it, where to store the record and how to undo it.

Consider existing search, parsers and tests first. Prefer one-off commands when memory is tight. Justify each install. Explain resource use, permissions and network access. For MCP, identify what runs, accessible files and data destinations. Defer connections with unclear boundaries.

Stop if no edits are needed or the request is report only. Otherwise wait for my choice.

## 4. Apply only approved items

Before edits, record a baseline on a synthetic sample. Create a private folder outside the project per approved scope. In changes.md record prompt version, scope, choices, software versions, paths, absent files and undo steps. Write initial SHA-256 hashes to SHA256SUMS. Keep secret-free copies or reversible fragments. Verify you can read and use the record to undo changes. If creation or verification fails, leave settings untouched.

Respect existing rules and configuration managers. Avoid duplicates. Verify source, authenticity, version, compatibility and license before installing. Never run scripts from links. Do not elevate privileges, weaken sandboxing or approvals, change global Git hooks, enable paid APIs, start extra model sessions without permission, commit or publish anything.

## 5. Verify the result

Repeat the sample and check existing tools. Verify global settings in two empty folders with the same profile. A local setting should apply in the selected project and be absent in an unrelated test folder. On failure, reverse only the problematic edit.

Report unverified steps. Compare correctness, time, calls and output size. Compare token counts only with equivalent counters, task, model and settings. Avoid double-counting cache or reasoning. Otherwise say “Tokens were not measured.”

After each change or undo, update changes.md and SHA256SUMS. Keep initial and final hashes. Always finish with the path to each rollback folder using a home directory variable, verification steps and undo steps. If nothing changed, say so. Never invent a path.

## Rollback on request

Confirm run and scope, check hashes and dependencies. Show a plan and wait for approval. Reverse only your edits. Preserve later changes, existing packages and shared dependencies. Avoid deletions if the record is missing or edits conflict. Recheck both folders and update the record.

**Before applying, state in chat** — 1. Scope. 2. What works. 3. Selected changes. Never ask twice. No approval or no record means no edits. After changes, return the rollback folder path.
