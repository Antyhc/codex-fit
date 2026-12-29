---
name: codex-fit-tune-parameters
description: Use to plan a manual comparison of values for one parameter when repeated small adjustments have no clear winner.
---

# Parameter Tuning

**When** — you keep adjusting the same setting and can compare the results in a repeatable scenario.

**Skip** — the value is specified, the change is irreversible or a trial could affect live data or safety.

**How**
Reply using only this chat. Do not access other chats, use tools, run commands, edit files, make network requests or launch subagents.

1. Identify the target, current value, units and safe range from this chat. If a necessary limit or baseline is missing, ask for it instead of guessing.
2. Suggest up to two alternatives within the agreed range. Keep all other inputs fixed and use the same test case for each value.
3. Give one observable comparison criterion and the original value to restore. Leave testing and the choice to the user. Never invent results.

**Return** — a baseline, alternatives, a manual comparison and a way to restore the baseline.

**Check** — only one parameter varies and the user can keep the original setting.

**Bad** — Increase the speed and change the easing until it feels right.

**Good** — Menu duration, allowed range 150–400 ms. Compare 250 ms (current), 150 and 400 with the same easing. Choose the shortest that keeps labels readable or keep 250.
