# Game Development

[Русский](game-development.ru.md) · [Full catalog](../README.md) · [Install and undo](../../docs/recipes.en.md#game-development)

Describe your task and share this page with Codex. Selection installs nothing.

**Plan only.** Use this chat to suggest up to three relevant skills, one per task. Skip equivalents under any name. If everything is covered, stop. If the task is unclear, ask one question and wait.
Do not open projects or links, run tools or change settings. Give a number, ID, benefit and check for each suggestion. Wait for the user to choose. Installation requires explicit approval.

- New mechanic — `task`. What should players do in the first minute and what must stay intact?
- Balancing — `tune`. How can we compare jump speeds under identical conditions?
- After a change — `replay`. Does the same seed still produce the previous map?
- Before handoff — `audit`. Which save-game requirements are verified?

| ID and file | Skill name | When to use | Skip when |
|---|---|---|---|
| [task](../task.en.md) | `codex-fit-check-task` | you need to clarify a feature or a large change before writing code | the change is routine or the goal, constraints and acceptance check are already clear |
| [tune](../tune.en.md) | `codex-fit-tune-parameters` | you keep adjusting the same setting and can compare the results in a repeatable scenario | the value is specified, the change is irreversible or a trial could affect live data or safety |
| [replay](../replay.en.md) | `codex-fit-compare-replays` | a specific property of the output must survive a change | you are tuning a parameter or have not defined what to compare |
| [audit](../audit.en.md) | `codex-fit-audit-features` | you need to verify promised behavior before delivery or handoff | the brief is still open, or you need a code review or test plan |
