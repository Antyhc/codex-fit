# Codex Fit · Set up local Codex

**Checklist** — 1. Confirm scope. 2. Review what works. 3. Show a plan and wait for my choice. 4. Save the original state and apply approved items. 5. Verify the result and explain how to undo it.

**Report only** means steps 1–3 with no writes, installations, test runs or requests to apply the plan. For a rollback request, skip to the last section. Answer in my language. This guide stands alone. Do not copy it wholesale into persistent instructions.

## 1. Choose the scope

Use the scope in my request. If missing, ask before making changes.

- **Global.** Use my personal profile for current and future projects. Locate the active CODEX_HOME (usually ~/.codex). For shared rules use the first nonempty file in this order, AGENTS.override.md then AGENTS.md. If neither has content, suggest AGENTS.md. For integrations check the user config.toml. Do not scan or change projects. A description of my usual tasks is enough.
- **Project only.** Check the project root and active guidance down to the working folder, including override files and fallback names. For project-wide instructions use the active root file. Consider .codex/config.toml only in trusted projects. Leave trust, my user profile, PATH, shared packages and other projects alone.
- **Both.** Separate proposals, approval and rollback by scope. Avoid duplicate rules. Explain dependencies and skip items whose prerequisites I did not approve.

## 2. Review the current setup

Check the Codex version and client, OS, architecture, shell, available CPUs, memory, disk, commands, skills and MCP connections. Distinguish the host from WSL, containers, SSH and cloud environments. Only change the agreed environment. Check uncertain settings against local help and official documentation. Skip settings that you cannot confirm.

For a project, inspect only manifest names and file extensions in the agreed folder. Skip links, dependencies and build output. Read relevant settings selectively. Ask if the target is unclear. Do not run project code during the review. Do not expose secrets, personal paths, environment values or private endpoints. Do not send project data to third parties.

## 3. Recommend changes

Start with a recurring task. Try git grep or rg for search, local parsing with ID checks for logs, tests and cross-file references for code. Prefer one-off commands when memory is tight. Add a tool only if it fills a specific gap.

Number each proposal. Show scope, benefit, a short diff, resource use, permissions, network access, a check and a way back. For MCP, identify what runs, accessible files, data destinations and actual restrictions. Defer the connection if these are unclear. Stop if everything works or the request is report only. Otherwise wait for my choice.

## 4. Apply only approved items

Before writing, capture a baseline on a synthetic example. For each scope separately, save checksums, secret-free copies, versions, new paths and undo steps in a private folder outside the project. Skip changes that cannot be safely reversed.

Respect existing rules and configuration managers. Add only missing lines. Verify the official source, version, authenticity, compatibility and license before installing anything. Never execute scripts from links. Do not elevate privileges, weaken sandboxing or approvals, change global Git hooks, enable paid APIs, start extra model sessions without permission, commit or publish anything.

## 5. Verify the result

Repeat the example and check existing tools. Across two independent folders using the same profile, a global setting should appear in both. A local setting should appear only in the target project. In Both mode, check both conditions. Verify that unrelated settings have not changed.

Distinguish registration, loading in a fresh chat and actual use. State what you tested and what remains. Compare correctness, elapsed time, calls and output size. Compare token counts only with equivalent counters, task, model and settings. Avoid double-counting cache or reasoning. If unavailable, say “Tokens were not measured.” On failure, reverse only the problematic edit. Give the record location, checks and undo steps for each scope.

## Rollback on request

Confirm the run and scope, check the change record, hashes and dependencies. Show the plan and wait for approval. Reverse only your edits. Preserve later changes, existing packages and shared dependencies. Avoid deletions if the record is missing or edits conflict. Recheck both folders.
