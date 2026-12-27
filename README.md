# Codex Fit

**[Читать на русском →](README.ru.md)** · [Start here](#start) · [Compare settings](#settings) · [Compare usage](#usage) · [Share preferences](#share)

**Describe a task and get a Codex setup plan for your computer.** If your tools already cover it, leave your setup alone.

![Codex Fit. One project or all of them. You decide.](assets/cover.svg)

<a id="start"></a>
## Start without downloading anything

1. Open a **new local Codex chat** in an empty folder.
2. Copy the prompt below. Replace the line about logs with your own task.
3. Send it and read the plan. You can stop here.

```text
Global mode. Report only.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
I often look for errors in large logs.
Check my profile and available commands. Stay out of my projects.
Give the client version, one useful step, a check and a way to undo it.
Tell me if my setup is fine. No edits or installs.
If the link is unavailable, ask me to paste the guide.
```

Link unavailable? Paste [START.en.md](START.en.md) into the chat. Sending a prompt uses your allowance. [Browser examples](#builder) make no model calls.

<details>
<summary><strong>Set up just one project</strong></summary>

Open the project root in Codex and use this prompt instead.

```text
Project only mode. Report only.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Check this project. Leave my profile and other projects alone.
Give the client version, current rules and one step with a check and an undo plan.
If the link fails, ask me to paste the guide. No edits or installs.
```

</details>

<details>
<summary><strong>Separate my shared preferences from project rules</strong></summary>

Open the project. You might want short error summaries everywhere and a checkout test in this app alone.

```text
Both mode. Report only.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Give the client version and separate suggestions for my profile and this project.
Explain how to check and undo each step. Avoid duplicates.
If the link fails, ask me to paste the guide. No edits or installs.
```

</details>

<a id="dialogue"></a>
<details>
<summary><strong>What will Codex suggest?</strong></summary>

![Example plan for both scopes before any edits.](assets/plan-en.svg)

</details>

<a id="builder"></a>
## Open the offline builder

[Download the ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip), extract it, double-click **Codex-Fit.html** and select **EN**. The page works offline.

| I want to… | Where to click |
|---|---|
| Get a prompt | **Build a prompt** → choose a task → **Copy prompt** |
| Check an update | [Compare settings](#settings) |
| Check token savings | [Compare usage](#usage) |
| Help a teammate | [Share preferences](#share) |

<details>
<summary><strong>Show the builder and explain the modes</strong></summary>

![The builder with both scopes, log analysis and no installs selected.](assets/builder-en.webp)

Choose one project, all projects or both. Select **By problem** or **By task**. Copy your prompt into a local Codex chat.

- **Report only** asks Codex to stop at the plan. Start here.
- **No installs** allows approved settings edits. It forbids package managers, updates, downloads and PATH changes.
- **Allow installs** requires separate approval for every install. Check which files, commands and network resources an MCP server can access.

The builder prepares text. Review the actions Codex requests. If the client version or rollback is unverified, leave files untouched.

For just the HTML, open [the file on GitHub](Codex-Fit.html) and click **Download raw file**. Taking a snapshot requires the script in the ZIP.

</details>

<a id="settings"></a>
## What changed after an update?

**Compare settings → Try an example**. Two files changed. The edit to `AGENTS.md` matches the record. Check the two identical MCP entries in `config.toml`.

![Sample comparison with two matching file hashes and two identical MCP definitions.](assets/maintenance-en.webp)

[Take a snapshot](docs/maintenance.md#english) before the update and another afterwards. Keep both private.

<a id="share"></a>
## How do I share a task?

1. Choose a task in **Build a prompt**.
2. Click **Share preferences → Save choice · JSON**. Send only `Codex-Fit-preferences.json`.
3. Your teammate selects **Share preferences → Choose preferences**, clicks **Copy check prompt** and pastes it into their local Codex.

The file shares only the task and reply style. [See the preview](docs/maintenance.md#sharing).

<a id="usage"></a>
## Did I use fewer tokens?

**Compare usage → Try an example**. Four fictional tasks used 16.67% fewer tokens overall. Without the last task, usage rose 4.55%. The expected tool call is missing from that task.

<details>
<summary><strong>Show the numbers</strong></summary>

![Fictional example. One task changes the conclusion.](assets/usage-en.webp)

</details>

For your own runs select **Back to my data**. [Find your numbers](docs/usage.md#english).

<a id="profile"></a>
## Check or undo a change

[Profile](docs/english.md) · [Project](docs/english.md#project) · [Two-chat test](docs/session.md#english) · [Undo a change](docs/english.md#rollback)

<a id="demo"></a>
<details>
<summary><strong>Try a 10,000-line log</strong></summary>

Run `python3 -I -B examples/log_demo.py` from the extracted folder with Python 3.10+. On Windows use `py -3` instead of `python3`. The [demo](examples/log_demo.py) measures text size in bytes. Token usage was not measured.

</details>

<a id="compatibility"></a>
<details>
<summary><strong>Compatibility and verification · v0.9.0</strong></summary>

For local Codex CLI and local sessions in the Codex app. Check `codex --version` and the app version separately. Take separate snapshots for Windows and WSL.

On December 27, 2026, we checked 216 prompt combinations in a browser on Linux, both from a file and via a local web server. We tested 24 sharing options, snapshot comparisons and preservation of later edits with synthetic data. We verified disabled MCP registrations and rollback in two temporary projects with CLI 0.172.0-alpha.2. The `debug prompt-input` check was unavailable. Fresh model sessions, the desktop app, Windows, WSL and macOS remain unverified.

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://learn.chatgpt.com/docs/extend/mcp) · [Changelog](https://learn.chatgpt.com/docs/changelog)

</details>

---

[Roadmap](docs/roadmap.md#english) · [What’s new](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Report an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.
