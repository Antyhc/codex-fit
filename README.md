# Codex Fit

**🌐 [Читать на русском](README.ru.md)**　·　[Quick start](#start)　·　[All recipes](#recipes)　·　[No GitHub access](#offline)

<a id="start"></a>
**Find Codex skills that fit your work with one prompt.** Codex checks your setup against 17 short recipes and suggests up to three you’re missing. You choose what to install. No download needed.

1. Copy the prompt using the button in the top right of the block.
2. Paste it into a new local Codex chat. If asked about your work, give one example.
3. Review the suggestions and reply in the same chat, for example “Install only item 1.”

```text
Compare my Codex profile (skills, AGENTS.md, config.toml) and tools with this catalog
https://github.com/Antyhc/codex-fit/blob/main/recipes/README.md
Stay out of projects. Never expose secrets or run code from the repo.
If the link fails, ask for the catalog. If my usual tasks are unclear, ask me.
Give up to 3 numbered suggestions. Skip duplicates and explain each benefit.
Make no changes or installs until I choose by number.
Then install only my choices for all projects. Get separate approval for software.
Verify the result and show how to undo it.
```

> Codex can miss a step. Decline any installation request that comes before your choice.

<a id="dialogue"></a>
![Sample reply. Search is already available. Codex suggests one skill for frequent log analysis and waits for your choice.](assets/plan-en.svg)

<a id="builder"></a>
**Copy prompt** on the [website](https://codex-fit.aheadiguana64.chatgpt.site/#en) gives you the same text.

[![Open Codex Fit in your browser](assets/cover.svg)](https://codex-fit.aheadiguana64.chatgpt.site/#en)

<details>
<summary>Choose recipes manually or set up one project</summary>

Select [Choose recipes manually](https://codex-fit.aheadiguana64.chatgpt.site/#en-recipes). Pick 1–3 recipes and a scope, then copy the prompt. After reviewing the plan, select **Choose skills** and send the follow-up in the same chat. The recipes are included, so Codex can work without GitHub access.

![On the website, copy the same prompt or open the manual picker.](assets/start-en.webp)

[Terminal setup, checks and undo](docs/recipes.en.md) · [Selection catalog](recipes/README.md)

</details>

<a id="recipes"></a>
## 17 Codex recipes

| Task | Skills |
|---|---|
| Debugging and performance | [Logs](recipes/logs.en.md) · [Stack traces](recipes/trace.en.md) · [Failing tests](recipes/failed.en.md) · [Slow code and N+1 queries](recipes/perf.en.md) |
| Search and comparison | [Code search](recipes/search.en.md) · [Call sites](recipes/calls.en.md) · [Unused code](recipes/unused.en.md) · [JSON and XML](recipes/config.en.md) |
| Review and commits | [Explain a PR](recipes/diff.en.md) · [Diff safety](recipes/secrets.en.md) · [Precommit](recipes/precommit.en.md) · [Commit message](recipes/commit.en.md) · [Changelog](recipes/changelog.en.md) |
| Testing and compatibility | [Forms](recipes/form.en.md) · [Coverage gaps](recipes/coverage.en.md) · [API changes](recipes/api.en.md) · [Dependency upgrades](recipes/deps.en.md) |

[When to use or skip each skill](recipes/README.md) · For a one-off task, paste just the recipe into Codex.

**How token-efficient skills help.** A synthetic log of 10,000 lines takes 139,006 tokens. A summary with counts and line numbers takes 35. These are text sizes in `o200k_base`. Total session usage varies. [Reproduce all three examples](docs/benefits.md#english)

## Why skills instead of AGENTS.md

- Keep rules for every task in `AGENTS.md`.
- Codex uses progressive disclosure. It can discover a skill before loading its full instructions.
- When Codex selects the skill, it reads `SKILL.md`. You can also call it by name.
- This leaves more context for your work than including every recipe in every chat. [How Codex skills work](https://developers.openai.com/codex/skills/)

## How to install

1. **Chat** · [Copy the prompt](#start) and approve only the items you want across your projects.
2. **Terminal** · [Preview with the local script](docs/recipes.en.md#terminal). From a downloaded copy, run `python3 -I -B scripts/recipes.py plan --lang en --global logs`. Review the paths and undo command before running `enable`.
3. **Other installers** · [Check the source and scope first](docs/recipes.en.md#installers). For English skills you can use `npx skills` or `$skill-installer` if available.

<details>
<summary>Install one English skill with npx</summary>

This runs a third-party CLI and installs log analysis for Codex in the current project. Only run it if you chose this skill and trust the CLI.

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs -a codex
```

</details>

In a new chat, try `$codex-fit-analyze-logs Find frequent errors in app.log`.

<a id="faq"></a>
## FAQ

[Token usage](#usage) · [Changes](#settings) · [Share](#share) · [Modes](#profile) · [Help](https://codex-fit.aheadiguana64.chatgpt.site/#en-help)

<details>
<summary><strong>Should I choose my profile or a project?</strong></summary>

The main prompt covers all your projects. In the [manual picker](https://codex-fit.aheadiguana64.chatgpt.site/#en-recipes), pick **All projects** to save skills in `~/.agents/skills/`. Choose **One project** for `.agents/skills/` under the repository root. For two separate plans, open [profile setup](https://codex-fit.aheadiguana64.chatgpt.site/#en-profile) and select **Profile and project**.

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
## If Codex can’t open GitHub

Paste the [catalog](recipes/README.md) into the same chat. Once you choose, share only the matching files from the table. To skip links, use the [manual picker](https://codex-fit.aheadiguana64.chatgpt.site/#en-recipes) or save the page in advance.

Download [Codex-Fit.html](Codex-Fit.html) with **Download raw file** and double-click it. The [ZIP](https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip) includes the scripts and examples.

<details>
<summary>Or build a prompt by hand</summary>

Pick one option below. Include 1–3 [recipes](#recipes) in the same message. See [REPORT.en.md](REPORT.en.md) for the standalone guide.

**For your profile**, open an empty folder. Replace the line about logs with your task.

```text
Global mode. Report only.
I often look for errors in large logs.
Evaluate the attached recipes for my profile. Stay out of my projects.
Ask for missing recipes. No writes, network or execution. Give a plan and stop.
Source — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
```

**For one project**, open its folder.

```text
Project only mode. Report only.
Evaluate the attached recipes for this project. Leave my profile and other projects alone.
Ask for missing recipes. No writes, network or execution. Give a plan and stop.
Source — https://raw.githubusercontent.com/Antyhc/codex-fit/main/REPORT.en.md
```

**For two separate plans**, open the project folder.

```text
Both mode. Report only.
Evaluate the attached recipes separately for my profile and this project. Avoid duplicates.
Ask for missing recipes. No writes, network or execution. Give a plan and stop.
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
<summary><strong>Compatibility and verification · v1.5.0</strong></summary>

For the local Codex CLI and local chats in the app. Check each client version separately. Windows and WSL can have different settings.

[Verification results](docs/verification.md#english) · [Full guide](START.en.md) · [Design guidelines](docs/design.md#english) · [Automated checks](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://developers.openai.com/codex/skills/) · [MCP](https://learn.chatgpt.com/docs/extend/mcp) · [Changelog](https://learn.chatgpt.com/docs/changelog)

</details>

---

[Roadmap](docs/roadmap.md#english) · [What’s new](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Report an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.

**Topics** · `codex-skills` · `codex-recipes` · `optimize-codex` · `token-efficient-skills` · `openai-codex` · `codex-cli` · `agents-md`
