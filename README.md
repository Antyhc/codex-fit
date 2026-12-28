# Codex Fit

**🌐 [Читать на русском](README.ru.md)**　·　[Quick start](#start)　·　[Use offline](#offline)

`AGENTS.md` tells Codex how to work. **Codex Fit helps you decide which rules are worth adding** by asking Codex to check your existing tools and suggest one step you can test on your own task.

[![Open Codex Fit · One prompt. A clear plan. You choose what to change.](assets/cover.svg)](https://codex-fit.aheadiguana64.chatgpt.site/#en)

> **Read the plan first.** Codex can miss a step. If it immediately asks to edit files or install something, decline the request.

<a id="start"></a>
<a id="builder"></a>
## Quick start

All you need is the Codex app or Codex CLI on your computer. There’s no need to install Codex Fit.

1. [Open Codex Fit](https://codex-fit.aheadiguana64.chatgpt.site/#en) and select **Copy prompt**. **My profile** and **Choose for me** are already selected.
2. Open an empty folder in Codex. Paste the prompt into a new local chat and send it. This uses your Codex allowance.
3. **Report only** gives you a plan. Check that the advice fits your task and includes a way to test it.

For a specific project, expand **Choose a project or describe a task** and select **One project**. Open that project’s folder in Codex.

<a id="dialogue"></a>
### What you get

> “Codex reads the entire log every time. I only need the lines marked ERROR.”

![Sample plan from Codex. Text search is available. Ask for lines containing ERROR and their line numbers. Check that the sample log returns only lines 7, 18 and 42.](assets/plan-en.svg)

<details>
<summary>See the first screen of Codex Fit</summary>

![Copy prompt with My profile and Choose for me selected.](assets/start-en.webp)

</details>

## What next?

In Codex Fit, open **Setup → What next?** and copy a follow-up. Send it in **the same Codex chat** that produced the plan.

- **Review the advice** to decide if a change is worth making.
- **Apply one item** to choose a single change and confirm how to undo it.
- **Check the result** to see if the change helped.
- **Undo a change** to restore a previous setting using the change record.

If your current setup works well, you can stop at the plan.

<a id="faq"></a>
## FAQ

[Token usage](#usage) · [Changes](#settings) · [Share](#share) · [Modes](#profile) · [Help](https://codex-fit.aheadiguana64.chatgpt.site/#en-help)

<details>
<summary><strong>Should I choose my profile or a project?</strong></summary>

- **My profile** checks shared rules for projects on this computer. Open an empty folder to keep project rules out of the check.
- **One project** checks the rules for a specific project. Open its root folder in Codex.
- **Profile and project** gives you two separate plans. Open your project folder to see which rules belong everywhere and which apply only here.

</details>

<details>
<summary><strong>Can I combine tasks?</strong></summary>

Yes. Expand **Choose a project or describe a task**. Under **My task**, try typing “I use Python to look for errors in logs.” With **Choose for me**, the browser looks for keywords and shows matching tasks. Open **More tasks and priorities** to choose your own or focus on quality, speed, token use, privacy or fewer dependencies. The default is **Balanced**.

</details>

<details>
<summary><strong>Where does my text go? When do I use tokens?</strong></summary>

Your browser adds the text from **My task** to the prompt. The text stays out of the file you share with a teammate and is never sent to the site. Review the prompt and remove secrets or personal details before sending it to Codex.

Copying a prompt or viewing an example uses no Codex tokens. Each prompt you send in chat counts toward your allowance.

</details>

<a id="usage"></a>
<details>
<summary><strong>How can I tell if I used fewer tokens?</strong></summary>

[Token usage → Try an example](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-demo). Across four fictional tasks, usage fell 16.67%. Without task four, usage rose 4.55%. There’s no record of the tool running on that task, so we can’t credit it for the savings.

![Four fictional tasks and how each affects the result.](assets/usage-en.webp)

[Compare your own runs](docs/usage.md#english) · [Open Token usage](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage)

</details>

<a id="settings"></a>
<details>
<summary><strong>What changed after the update?</strong></summary>

[Changes → Try an example](https://codex-fit.aheadiguana64.chatgpt.site/#en-settings-demo). In this example the `AGENTS.md` change matches the record. Two identical connections in `config.toml` deserve a closer look.

![Two snapshots with a duplicate warning.](assets/maintenance-en.webp)

[Take your own snapshots](docs/maintenance.md#english) · [Open Changes](https://codex-fit.aheadiguana64.chatgpt.site/#en-settings)

</details>

<a id="share"></a>
<details>
<summary><strong>How do I share a choice with a teammate?</strong></summary>

1. In **Setup**, expand **Choose a project or describe a task** and pick your main task.
2. **In the same browser tab**, open **Share**. Check the task, choose a reply style and select **Save choice · JSON**.
3. Send only `Codex-Fit-preferences.json`. Your teammate opens it under [Share](https://codex-fit.aheadiguana64.chatgpt.site/#en-share) on their own computer.

The file contains only the main task you picked from the list and the reply style. The file skips the text from **My task**, paths, permissions and snapshots.

![Transfer the task and reply style without paths, history or permissions.](assets/transfer-en.webp)

[See what the file contains](docs/maintenance.md#sharing)

</details>

<a id="profile"></a>
<details>
<summary><strong>Which mode should I choose?</strong></summary>

Open [Advanced settings](https://codex-fit.aheadiguana64.chatgpt.site/#en-advanced).

- **Report only** asks Codex to stop after the plan.
- **No installs** allows only approved changes to settings.
- **Allow installs** requires separate approval for each installation.

Stay in **Report only** if the client version or the undo procedure is unclear. Before connecting an MCP server, check which files, commands and network resources it can access.

Keep the path to the change record. If the file changed again, compare versions before restoring anything.

![Advanced settings with task and mode selection.](assets/builder-en.webp)

[Check your profile](docs/english.md) · [Check a project](docs/english.md#project) · [Two fresh chats](docs/session.md#english) · [Undo](docs/english.md#rollback)

</details>

<a id="offline"></a>
## Use offline

Download [Codex-Fit.html](Codex-Fit.html) with **Download raw file** and double-click it. The [ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) includes the scripts and examples.

<details>
<summary>Or copy a prompt directly from this page</summary>

For your profile, open an empty folder. Replace the line about logs with your task. If the link fails, paste the contents of [REPORT.en.md](REPORT.en.md).

```text
Global mode. Report only.
Before checking anything, confirm the goal, scope, mode and stopping point in one line.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
I often look for errors in large logs.
Check my profile and available commands. Stay out of my projects.
Give the client version, one useful step, a check and a way to undo it.
Tell me if my setup is fine. No edits or installs.
If the link is unavailable, ask me to paste the guide.
```

**For a single project**, open its folder and send this prompt.

```text
Project only mode. Report only.
Before checking anything, confirm the goal, scope, mode and stopping point in one line.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
Check this project. Leave my profile and other projects alone.
Give the client version, current rules and one step with a check and an undo plan.
If the link fails, ask me to paste the guide. No edits or installs.
```

**For two separate plans**, open your project and use this version.

```text
Both mode. Report only.
Before checking anything, confirm the goal, scope, mode and stopping point in one line.
Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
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
<summary><strong>Compatibility and verification · v1.1.1</strong></summary>

For the local Codex CLI and local chats in the app. Check each client version separately. Windows and WSL can have different settings.

[What we verified in v1.1](docs/verification.md#english) · [Full guide](START.en.md) · [Design guidelines](docs/design.md#english) · [Automated checks](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://learn.chatgpt.com/docs/extend/mcp) · [Changelog](https://learn.chatgpt.com/docs/changelog)

</details>

---

[Roadmap](docs/roadmap.md#english) · [What’s new](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Report an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.
