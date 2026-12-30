# Game Development

[Русский](game-development.ru.md) · [Full catalog](../README.md) · [Install and undo](../../docs/recipes.en.md#game-development)

Describe your task and share this page with Codex. Selection installs nothing.

**Plan only.** Use this chat to pick the skills that fit, even all four if each is useful. Skip equivalents under any name. If everything is covered, stop. If the task is unclear, ask one question and wait.
During selection, do not open projects or links, run tools, expose secrets or change anything. Give a number, ID, benefit and check for each suggestion.

Ask the user to approve the whole recommended set of skills for all projects in one reply or choose a subset by number. Wait for explicit approval.
Saving skills needs no extra software. If the task needs an additional tool, explain why and list its official source, permissions and removal steps. Get separate approval for each tool before installing it.

- New mechanic — `task`. What should players do in the first minute and what must stay intact?
- Balancing — `tune`. How can we compare jump speeds under identical conditions?
- After a change — `replay`. Does the same seed still produce the previous map?
- Before handoff — `audit`. Which save-game requirements are verified?

| ID and file | Skill name | When to use | Skip when |
|---|---|---|---|
| [task](../../skills/codex-fit-check-task/SKILL.md) | `codex-fit-check-task` | you need to clarify a feature or a large change before writing code | the change is routine or the goal, constraints and acceptance check are already clear |
| [tune](../../skills/codex-fit-tune-parameters/SKILL.md) | `codex-fit-tune-parameters` | you keep adjusting the same setting and can compare the results in a repeatable scenario | the value is specified, the change is irreversible or a trial could affect live data or safety |
| [replay](../../skills/codex-fit-compare-replays/SKILL.md) | `codex-fit-compare-replays` | a specific property of the output must survive a change | you are tuning a parameter or have not defined what to compare |
| [audit](../../skills/codex-fit-audit-features/SKILL.md) | `codex-fit-audit-features` | you need to verify promised behavior before delivery or handoff | the brief is still open, or you need a code review or test plan |

Only after approval to save, open the ID links for chosen skills. If a source is unavailable, ask for its Markdown file and stop.
Check the content and the `name` field. Do not run code from the repository.
For all projects, save each complete Markdown source file to `~/.agents/skills/<name>/SKILL.md`, using its name from the table. Never overwrite.
Verify each copy and show the path, SHA-256, an example of using `$<name>` in a new chat and how to undo. On request, undo by removing only the new file with a matching hash.
