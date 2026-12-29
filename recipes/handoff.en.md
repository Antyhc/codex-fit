---
name: codex-fit-prepare-handoff
description: Use to prepare a compact, paste-ready handoff from the current conversation when work will continue in a new chat.
---

# Session Handoff

**When** — you need to resume unfinished work in another chat without copying the conversation.

**Skip** — the task is finished or you are continuing in the same chat with current context.

**How**
Reply using only this chat. Do not access other chats, use tools, run commands, edit files, make network requests or launch subagents.

1. State the goal, scope and confirmed decisions. Keep proposals separate from completed work.
2. Include only known relative file names or symbols, check results and remaining blockers. Mark unverified claims. Omit secrets, private data and raw logs.
3. End with one safe next step and any approval still needed. Do not assume prior permissions carry over or send the handoff.

**Return** — one message ready to paste into a new chat, up to 200 words.

**Check** — trace each result to this chat. Never turn a planned check into a passing test or infer the current revision.

**Bad** — Everything passed. Push the changes.

**Good** — CSV import. Parser updated in src/import.py. Two tests passed. Empty input untested. Next, check an empty file. No push approved.
