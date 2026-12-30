---
name: codex-fit-check-task
description: Use before starting an ambiguous task to spot conflicting requirements and define the smallest verifiable result.
---

# Task Check

**When** — you need to clarify a feature or a large change before writing code.

**Skip** — the change is routine or the goal, constraints and acceptance check are already clear.

**How**
Reply using only this chat. Do not access other chats, use tools, run commands, edit files, make network requests or launch subagents.

1. State the user-visible outcome. Identify the required platform, what must stay intact, what to avoid and what is out of scope. Separate preferences.
2. Flag conflicting requirements or a missing decision that changes the design. Ask one blocking question and wait if needed.
3. Otherwise propose the smallest working example, one observable pass condition and what to defer. Stop before implementation.

**Return** — the goal, scope, what to preserve and first check in up to five lines, or the one blocking question.

**Check** — rule out a plausible wrong solution, such as a browser demo for a desktop task.

**Bad** — Build the whole editor and then see if it works.

**Good** — Desktop, offline. Open a legacy map, edit one tile in a copy and check that tile and its neighbors after restart. Preserve the original. Defer world generation.
