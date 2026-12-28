# Codex Fit

**[Читать на русском](README.ru.md)** · [Quick start](#start) · [Use offline](#offline)

Does Codex miss your instructions or use up your allowance too quickly? Pick a task and get a prompt that checks your local setup. **Your first reply is a plan. No edits or installs requested.**

[![Open Codex Fit](assets/cover.svg)](https://codex-fit.aheadiguana64.chatgpt.site/#en)

<a id="start"></a>
<a id="builder"></a>
## First run

1. [Open the builder](https://codex-fit.aheadiguana64.chatgpt.site/#en). Keep **My profile** and **First setup** selected. No download needed.
2. Select **Copy prompt**. Open an empty folder in Codex and start a new local chat.
3. Paste and send. Read what Codex found and the first step it suggests. You can stop here.

To check one folder, select **One project** and open that folder in Codex. Choose **Profile and project** for two separate plans.

The builder prepares text in your browser. Sending it uses your Codex allowance. Decline any requests to edit or install during the first check.

<a id="dialogue"></a>
### What to expect

> **You** · “I keep reading an entire log just to find a few errors.”
>
> **Sample reply** · “You already have a search tool. Start with error codes and line numbers. Check a small sample for missed errors. No installation needed.”

<details>
<summary>See the first screen and an example with two plans</summary>

![First setup with shared preferences and report only.](assets/start-en.webp)

![Example. Summarize logs everywhere and check a specific button in one project.](assets/plan-en.svg)

</details>

## What next?

[Compare usage](#usage) · [Compare settings](#settings) · [Share preferences](#share) · [Check or undo a change](#profile)

<a id="usage"></a>
<details>
<summary><strong>Did I use fewer tokens?</strong></summary>

[Compare usage → Try an example](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage). Usage fell 16.67% overall. Leave out one task and usage rose 4.55%. The expected tool never ran on that task, so the numbers cannot show it caused the savings.

![Four fictional tasks and how each affects the result.](assets/usage-en.webp)

[Compare your own runs](docs/usage.md#english)

</details>

<a id="settings"></a>
<details>
<summary><strong>What changed after the update?</strong></summary>

[Compare settings → Try an example](https://codex-fit.aheadiguana64.chatgpt.site/#en-settings). In this example the `AGENTS.md` change matches the record. Two identical connections in `config.toml` deserve a closer look.

![Two snapshots with a duplicate warning.](assets/maintenance-en.webp)

[Take your own snapshots](docs/maintenance.md#english) and keep them private.

</details>

<a id="share"></a>
<details>
<summary><strong>Share a task with a teammate</strong></summary>

Choose a task on the first screen. Select [Share preferences → Save choice · JSON](https://codex-fit.aheadiguana64.chatgpt.site/#en-share). Send only `Codex-Fit-preferences.json`. Your teammate opens the file in the same section to get a fresh prompt for their computer.

![Transfer the task and reply style without paths, history or permissions.](assets/transfer-en.webp)

[See what the file contains](docs/maintenance.md#sharing)

</details>

<a id="profile"></a>
<details>
<summary><strong>Approve changes, check the result or undo an edit</strong></summary>

Open [Advanced settings](https://codex-fit.aheadiguana64.chatgpt.site/#en-advanced). **No installs** allows only approved settings edits. **Allow installs** requires separate approval for each install. Check which files, commands and network resources an MCP server can access.

Stay in **Report only** if the client version or the undo procedure is unclear. Keep the path to the change record. If the file changed again, compare versions before restoring anything.

![Advanced settings with task and mode selection.](assets/builder-en.webp)

[Check your profile](docs/english.md) · [Check a project](docs/english.md#project) · [Two fresh chats](docs/session.md#english) · [Undo](docs/english.md#rollback)

</details>

<a id="offline"></a>
## Use offline

Download [Codex-Fit.html](Codex-Fit.html) with **Download raw file** and double-click it. The [ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) includes the scripts and examples.

<details>
<summary>Or copy a prompt directly from this page</summary>

For your profile, open an empty folder. Replace the line about logs with your task. If the link fails, paste the contents of [START.en.md](START.en.md).

```text
Global mode. Report only.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
I often look for errors in large logs.
Check my profile and available commands. Stay out of my projects.
Give the client version, one useful step, a check and a way to undo it.
Tell me if my setup is fine. No edits or installs.
If the link is unavailable, ask me to paste the guide.
```

**For a single project**, open its folder and send this prompt.

```text
Project only mode. Report only.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Check this project. Leave my profile and other projects alone.
Give the client version, current rules and one step with a check and an undo plan.
If the link fails, ask me to paste the guide. No edits or installs.
```

**For two separate plans**, open your project and use this version.

```text
Both mode. Report only.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Give the client version and separate suggestions for my profile and this project.
Explain how to check and undo each step. Avoid duplicates.
If the link fails, ask me to paste the guide. No edits or installs.
```

</details>

<a id="demo"></a>
<details>
<summary><strong>Try a 10,000-line log</strong></summary>

Run `python3 -I -B examples/log_demo.py` from the extracted folder with Python 3.10+. On Windows use `py -3` instead of `python3`. The [demo](examples/log_demo.py) measures text size in bytes. Token usage was not measured.

</details>

<a id="compatibility"></a>
<details>
<summary><strong>Compatibility and verification · v1.0.0</strong></summary>

For the local Codex CLI and local chats in the app. Check each client version separately. Windows and WSL can have different settings.

[What we verified in v1.0](docs/verification.md#english) · [Design guidelines](docs/design.md#english) · [Automated checks](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://learn.chatgpt.com/docs/extend/mcp) · [Changelog](https://learn.chatgpt.com/docs/changelog)

</details>

---

[Roadmap](docs/roadmap.md#english) · [What’s new](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Report an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.
