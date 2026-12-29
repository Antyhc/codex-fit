# Codex Fit

**🌐 [Читать на русском](README.ru.md)**　·　[Quick start](#start)　·　[Use offline](#offline)

**Codex Fit is a collection of ready-to-use recipes for Codex. Setup is optional.** For example, Codex can scan a log and return just the error counts and line numbers. No need to write your own `AGENTS.md` rules.

[![Build a prompt in Codex Fit · Choose 1–3 of 5 ready-to-use recipes](assets/cover.svg)](https://codex-fit.aheadiguana64.chatgpt.site/#en)

> **Read the plan first.** Codex can miss a step. If it immediately asks to edit files or install something, decline the request.

<a id="start"></a>
<a id="builder"></a>
## Quick start

1. [Open Codex Fit](https://codex-fit.aheadiguana64.chatgpt.site/#en). Log analysis is already selected. Pick 1–3 recipes and optionally describe your task.
2. Choose **All projects** or **One project** and select **Copy prompt**.
3. In the Codex app or Codex CLI, open an empty folder to check your profile or the project folder to check one project. Send the prompt in a new local chat.

In **Report only** mode, Codex checks what already works, suggests recipes to add and explains how to test them. There’s no need to install Codex Fit. Sending the prompt uses your Codex allowance.

<a id="dialogue"></a>
### Sample plan

![Add log analysis to your profile. The chat shows only a summary — E_IO twice on lines 1 and 3, E_NET once on line 2.](assets/plan-en.svg)

<details>
<summary>See the first screen of Codex Fit</summary>

![Recipe picker with log analysis selected.](assets/start-en.webp)

</details>

## Reuse recipes in future chats

1. Return to Codex Fit and expand **Got a plan? Save recipes in Codex**.
2. Select only the recipes you want to keep. Open **Review the follow-up** and check the destination folder.
3. If you approve creating the files, select **Copy the follow-up** and send it in **the same chat**. Keep the undo instructions.

Codex saves recipes as skills in `~/.agents/skills/` for all projects or `.agents/skills/` inside one project. Codex may pick a skill automatically in a new chat. If it misses one, ask for it by name, such as `$codex-fit-analyze-logs`.

[Verify, save via the command line or undo](docs/recipes.en.md) · [Advanced settings](https://codex-fit.aheadiguana64.chatgpt.site/#en-advanced)

<a id="recipes"></a>
## Five ready-to-use recipes

For a one-off task, copy the recipe text directly into your chat.

- [Analyze logs](recipes/logs.en.md) — error counts by code and the first few matching line numbers.
- [Search code](recipes/search.en.md) — when to use `git grep` or `rg`.
- [Test a form](recipes/form.en.md) — submit, handle errors and cancel using test data.
- [Find call sites](recipes/calls.en.md) — where a function or method is actually called.
- [Review staged changes](recipes/precommit.en.md) — catch unintended files before a commit.

<a id="faq"></a>
## FAQ

[Token usage](#usage) · [Changes](#settings) · [Share](#share) · [Modes](#profile) · [Help](https://codex-fit.aheadiguana64.chatgpt.site/#en-help)

<details>
<summary><strong>Should I choose my profile or a project?</strong></summary>

Pick **All projects** for tasks you repeat across projects on this computer. Choose **One project** for rules specific to a repository. For two separate plans, open [profile setup](https://codex-fit.aheadiguana64.chatgpt.site/#en-profile) and select **Profile and project**.

</details>

<details>
<summary><strong>Where does my text go? When do I use tokens?</strong></summary>

Your browser adds your description to the prompt without sending it to the site or including it in the file you share with teammates. Remove secrets and personal details before sending it to Codex.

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

1. In [profile setup](https://codex-fit.aheadiguana64.chatgpt.site/#en-profile), expand **Choose a project or describe a task** and pick your main task.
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
<summary>Or build a prompt by hand</summary>

Pick one option below. In the same message, paste the text of [REPORT.en.md](REPORT.en.md) and 1–3 [recipes from the list](#recipes). The URL in each prompt identifies the source. There’s no need to open it.

**For your profile**, open an empty folder. Replace the line about logs with your task.

```text
Global mode. Report only.
I often look for errors in large logs.
Evaluate the attached recipes for my profile. Stay out of my projects.
Use the attached text. Ask me to paste it if missing. Stay offline.
Source — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
```

**For one project**, open its folder.

```text
Project only mode. Report only.
Evaluate the attached recipes for this project. Leave my profile and other projects alone.
Use the attached text. Ask me to paste it if missing. Stay offline.
Source — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
```

**For two separate plans**, open the project folder.

```text
Both mode. Report only.
Evaluate the attached recipes separately for my profile and this project. Avoid duplicates.
Use the attached text. Ask me to paste it if missing. Stay offline.
Source — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
```

</details>

<a id="demo"></a>
<details>
<summary><strong>Try a 10,000-line log</strong></summary>

Run `python3 -I -B examples/log_demo.py` from the extracted folder with Python 3.10+. On Windows use `py -3` instead of `python3`. The [demo](examples/log_demo.py) measures text size in bytes. Token usage was not measured.

</details>

<a id="compatibility"></a>
<details>
<summary><strong>Compatibility and verification · v1.2.0</strong></summary>

For the local Codex CLI and local chats in the app. Check each client version separately. Windows and WSL can have different settings.

[Verification results](docs/verification.md#english) · [Full guide](START.en.md) · [Design guidelines](docs/design.md#english) · [Automated checks](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://learn.chatgpt.com/docs/extend/mcp) · [Changelog](https://learn.chatgpt.com/docs/changelog)

</details>

---

[Roadmap](docs/roadmap.md#english) · [What’s new](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Report an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.
