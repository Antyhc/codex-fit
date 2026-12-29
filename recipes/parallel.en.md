---
name: codex-fit-plan-parallel-work
description: Use to plan whether parts of a coding task can proceed independently and how to combine their results without starting any work.
---

# Parallel Plan

**When** — several changes might be independent and you need an order for integrating them.

**Skip** — the task is small, every step depends on the previous one or the order is already settled.

**How**
Reply using only this chat. Do not access other chats, use tools, run commands, edit files, make network requests or launch subagents.

1. Identify the common starting version, shared files and interfaces from this chat. Mark unknowns. Do not create branches or assign work.
2. For each part, list its inputs, files it would change and one acceptance check. Separate parts only if their changes and dependencies do not conflict.
3. Order shared work first. Give a merge order and a check after each merge. If independence is unclear, recommend a sequence and explain why.

**Return** — a short plan with dependencies, parallel parts, merge order and checks.

**Check** — two parts must never make conflicting assumptions about a shared interface, even in different files.

**Bad** — Start two agents for the API and UI now.

**Good** — Agree on the response fields first. Then plan the parser and the UI fixture separately. Check parsing after the first merge and rendering after the second.
