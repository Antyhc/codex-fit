# Codex Fit

**[Читать на русском →](README.ru.md)**　·　[Set up Codex](#start)　·　[Compare usage](#usage)

Does Codex miss a rule or use too many tokens on a familiar task? Start with one prompt. You get a plan for your machine and decide whether anything needs to change.

![Codex Fit. One prompt. One project or all of them. You decide.](assets/cover.svg)

<a id="start"></a>
## Set up Codex

**Already have Codex? There’s nothing to download.** Sending a prompt uses your plan allowance. To explore without a model call, [try the comparison example](#usage).

1. Open a new local Codex chat in an empty folder.
2. Paste the prompt below into the chat. Replace the log example with a task you do often and send it.
3. Look for your Codex version, what already works and how to check one change. **Report only** asks Codex to stop at the plan.

```text
Global mode. Report only. Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
I often look for errors in large logs. Check my profile and available tools. Stay out of my projects.
Give the client version and one step with a check and an undo plan. Tell me if my setup is fine.
If the guide is unavailable, ask me to paste it. Stop at the plan. No writes or installs.
```

<details>
<summary><strong>Set up only one project</strong></summary>

Open the project root in Codex and use this prompt.

```text
Project only mode. Report only. Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Check this project. Leave my profile and other projects alone.
Give the client version, existing rules and one step with a check and an undo plan.
If the guide is unavailable, ask me to paste it. Stop at the plan. No writes or installs.
```

</details>

<details>
<summary><strong>Separate my shared preferences from project rules</strong></summary>

Open the project. Shared preferences belong in your profile. Checks specific to this application belong in its own folder.

```text
Both mode. Report only. Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Give the client version and separate plans for my profile and this project. Avoid duplicates.
Explain how to check and undo each step independently.
If the guide is unavailable, ask me to paste it. Stop at the plan. No writes or installs.
```

</details>

If Codex cannot follow the link, paste [the guide](START.en.md) into the same chat.

<a id="dialogue"></a>
<details>
<summary><strong>What will Codex suggest?</strong></summary>

For example, you might want a short error summary in every project and a test for the Cancel button in just one application. The plan shows where to keep each rule.

![Example plan for both scopes before any edits.](assets/plan-en.svg)

</details>

<a id="usage"></a>
## Compare usage before and after a change

**Try the example without a model call.** [Download the ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip), extract it and open **Codex-Fit.html** in a browser. Select **EN → Compare usage → Try an example**.

![Fictional example. Token usage fell by 16.67% but rose by 4.55% without task four.](assets/usage-en.webp)

In this example usage drops from 60,000 to 50,000 tokens. One task accounts for the entire reduction, and the expected tool call is missing from that task. That’s too little evidence to recommend an install.

Select **Back to my data**. Enter input and output tokens for two runs of the same task or choose two files. The page works offline. Keep logs private as they can contain sensitive data.

[Find your numbers and read the report →](docs/usage.md#english)

<a id="builder"></a>
## Build a prompt for your task

Select **Build a prompt** in the same file. For just the HTML, open [the file on GitHub](Codex-Fit.html), click **Download raw file**, open the saved copy and choose **EN**.

1. Choose where the settings should apply — all projects, one project or both.
2. Select **By problem** or **By task**. Try “Ignored rules” or “Server and API”.
3. Keep **Report only**, click **Copy prompt** and paste it into your local Codex chat.

<details>
<summary><strong>See the builder and options for making changes</strong></summary>

![The builder with both scopes, log analysis and no installs selected.](assets/builder-en.webp)

- **No installs** allows approved settings edits. It forbids package managers, updates, downloads and PATH changes.
- **Allow installs** requires separate approval for each install. Check which files, commands and network resources an MCP server can access.

The builder prepares a prompt. Codex controls permissions. Review actions as they come up. If the client version is unknown, stop at the plan. Without verified rollback, ask for a redacted diff in chat and leave files untouched.

</details>

<a id="profile"></a>
## Verify or undo a change

Open two fresh chats with the same profile, one inside the project and one outside. Give them the same task without mentioning the rule. A project rule should affect only the first chat.

[Check your profile](docs/english.md) · [Check a project](docs/english.md#project) · [Compare replies](docs/session.md#english) · [Undo a change](docs/english.md#rollback)

<a id="demo"></a>
<details>
<summary><strong>Try a 10,000-line log</strong></summary>

From an extracted copy run `python3 -I -B examples/log_demo.py` with Python 3.10+. On Windows use `py -3` instead of `python3`.

The [demo](examples/log_demo.py) generates a log in memory. A 59-byte summary retains the error counts and IDs, including the final entry. This example measures bytes. Token usage was not measured.

</details>

<a id="compatibility"></a>
<details>
<summary><strong>Compatibility and verification · v0.9.0</strong></summary>

For local Codex CLI and local sessions in the Codex app. Check `codex --version` and the app version separately. If you use both Windows and WSL, check each profile separately.

On December 27, 2026, we tested 216 builder combinations, synthetic imports, calculations and export on Linux. We checked disabled MCP registrations and rollback in two temporary repositories with CLI 0.172.0-alpha.2. The `debug prompt-input` check was unavailable. Fresh chat rule loading, live model behavior, Windows, WSL, macOS and the desktop app remain unverified.

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://developers.openai.com/codex/mcp/) · [Changelog](https://learn.chatgpt.com/docs/changelog)

</details>

---

[Roadmap](docs/roadmap.md#english) · [Changes](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Report an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.
