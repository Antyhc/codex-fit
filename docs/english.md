# Codex Fit · Quick start

[Русский](../README.md) · [Instructions](../START.md) · [Offline prompt builder](../Codex-Fit.html)

Use the same approach to log files everywhere, but keep the test command for your website in that project. Codex Fit helps you decide which settings belong where.

## All projects on this computer

Open your local Codex in any empty folder. Paste this request and add a sentence about your usual work.

```text
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.md
and follow it in English. Use global mode («Глобально»).
Suggest changes to my personal Codex profile for current and future projects.
Leave project folders alone. Explain what I gain and how to undo each change.
Wait for my approval. Apply only the items I choose, then check two test folders.
Do not run scripts from the web. If the link fails, ask me to attach START.md.
```

These settings follow the same local Codex home. A project can add its own rules. A different computer, account or environment may have its own profile.

## Just one project

Open the project root and paste this request.

```text
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.md
and follow it in English. Use project mode («Только этот проект»).
Keep all changes inside this project. Leave my Codex profile untouched.
Show a plan and wait for approval. Verify that other projects are unaffected.
Do not run scripts from the web. If the link fails, ask me to attach START.md.
```

## Both

```text
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.md
and follow it in English. Use both scopes («Оба»).
Show separate plans for my profile and the current project. Wait for my choice.
Apply only approved items and show how to check and undo each part separately.
Do not run scripts from the web. If the link fails, ask me to attach START.md.
```

For a read-only review, add **“Report only («Только отчёт»). Make no changes.”** If links are unavailable, attach [START.md](../START.md). The Russian-language HTML file also contains the full instructions. It works offline and only prepares text. Sending the prompt to Codex uses your account limits.

## Try a small example

With Python 3.10 or later, run `python3 -I -B scripts/profile.py --global` for a summary of your machine without scanning project folders. Pass a project directory **instead of** the flag for a project summary. No packages are installed.

Run `python3 -I -B examples/log_demo.py` to see a 316,779-byte test log reduced to a 59-byte answer with every requested error count and ID. This measures text size. Token usage and cost depend on the session.

## Undo a change

Keep the location of the change record. Ask Codex to preview a rollback for the profile, the project or both. Preserve later edits and check the result after approval. Without a change record, avoid guessing which files to delete.

[How Codex reads instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic)
