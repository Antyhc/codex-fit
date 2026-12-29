# Codex Fit [![Verify Codex Fit](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml/badge.svg?branch=main&event=push)](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

**🌐 [Читать на русском](README.ru.md)**　·　[Quick start](#start)　·　[All recipes](#recipes)　·　[No GitHub access](#offline)

<a id="start"></a>
**One prompt finds Codex skills that fit your work.** Get help with recurring tasks like counting log errors or drafting pull requests. There are 27 skills to choose from.

[The fit shortcut and 40 runs](docs/automatic.md#english) · [Prepare locally](docs/prepare.md#english) · [How much text reaches chat](docs/benefits.md#english)

## How is this different from a skills list?

1. **Copy the prompt** into a new local Codex chat. No download needed.
2. **Codex checks your setup.** If it asks, describe one frequent task. It suggests up to three skills and skips duplicates.
3. **Reply with the numbers** you want to save across projects. If you have what you need, stop there.

```text
Compare my Codex profile (skills, AGENTS.md, config.toml) and tools with this catalog
https://github.com/Antyhc/codex-fit/blob/main/recipes/README.md
Stay out of projects. Never share secrets or run code from the repo.
If the link fails, ask for the catalog. If unclear, ask me what I often do by hand.
Suggest up to 3 skills. Skip duplicates. Give numbers, benefits and checks. If I’m covered, say so.
No changes or installs until I choose by number.
Save only my choices for all projects. Get separate approval for software.
Verify and show how to undo.
```

> Codex can miss a step. Decline any installation request that comes before your choice.

<a id="dialogue"></a>
### A sample conversation

> **You** · I often read error logs and write PR descriptions. I already have code search.
>
> **Codex** · I’ll skip search. Two skills could help.<br>
> **1. Log analysis** gives you error counts and line numbers.<br>
> **2. PR descriptions** summarize the change, checks and risks.<br>
> Which should I save for all projects?
>
> **You** · Install only item 1.

Once saved, try `$codex-fit-analyze-logs Find errors in app.log` in a new chat. Use your own file name. If Codex misses a skill, call it by name.

Choosing a number saves the skill text only. For repeated tasks, you can also [run three optional Python tools](docs/recipes.en.md#helpers) without opening Codex.

### Typical results

These examples use synthetic data. [How to check recommendations](docs/selection.md#english)

| Task | Sample reply |
|---|---|
| 10,000 log lines | Three errors. `E_IO` on lines 1 and 5,000. `E_Карта` on line 10,000. |
| 102 matches for `retry_limit` | `src/retry.py:1–2` sets the limits. `tests/test_retry.py:4–103` checks 100 inputs. |
| Explain a PR | The retry limit rose from 5 to 10 at `src/retry.py:2`. 44 checks changed. Tests haven’t run. |
| Eight test failures | Six tests couldn’t find `rates.csv`. Two expected 3 and got 5. Check for the missing file first. |

[Reproduce the measurements](docs/benefits.md#repeat-en) · The log takes 139,006 tokens in full and 35 as a summary. Those figures measure text size. [56 sessions in v1.7](docs/benchmark.md#english) showed no consistent savings over a whole task.

**Editing Python?** [Development mode in 2.1](docs/development.md#english) selects functions before you share code and groups repeated unittest failures. Start with a local environment check. In our pilot, overall token usage rose 1.67%. [Four editing tasks compared](docs/development.md#results).

**For questions about data.** [Enable fit for one project](docs/automatic.md#english), then type `fit logs app.jsonl` in a new chat. The summary reaches the model on the first turn. Across three synthetic tasks all six pairs used fewer tokens. [Results and limitations](docs/automatic.md#english).

**Working with a large file?** [Prepare the first message locally](docs/prepare.md#english). A million synthetic log lines became an 83-token English prompt. Inspect it before sharing. This measures the text you paste, not total session usage.

**Should you add scripts?** In our [v1.8 test](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-large), search used 11.84% fewer tokens with a script. Logs and Git checks used more. We ran just two comparisons per task. Start with the prompt above.

<img src="assets/plan-en.svg" width="540" alt="A sample plan for a 10,000-line log. Codex skips search and waits for you to approve log analysis.">

<a id="builder"></a>
### Prefer a website?

[![One prompt. Codex suggests skills for your work. Open Codex Fit.](assets/cover.svg)](https://codex-fit.aheadiguana64.chatgpt.site/#en)

**Copy prompt** on the [website](https://codex-fit.aheadiguana64.chatgpt.site/#en) gives you the same text. You can also pick skills for just one project.

<details>
<summary>Choose recipes manually or set up one project</summary>

Select [Choose recipes manually](https://codex-fit.aheadiguana64.chatgpt.site/#en-recipes). Search by keyword or browse seven groups. Pick 1–3 recipes and a scope, then copy the prompt. After reviewing the plan, select **Choose skills** and send the follow-up in the same chat. The recipes are included, so Codex can work without GitHub access.

![On the website, copy the same prompt or open the manual picker.](assets/start-en.webp)

[Terminal setup, checks and undo](docs/recipes.en.md) · [Selection catalog](recipes/README.md)

</details>

<a id="recipes"></a>
## 27 Codex recipes

For a one-off task, open a recipe and paste it into chat. For recurring work, save it as a skill. These token-efficient skills for Codex focus on the evidence you need.

| Task | Skills |
|---|---|
| Logs and CI errors | [Logs](recipes/logs.en.md) · [Stack traces](recipes/trace.en.md) · [CI failures](recipes/ci.en.md) |
| Tests and coverage | [Forms](recipes/form.en.md) · [Failing tests](recipes/failed.en.md) · [Missing scenarios](recipes/coverage.en.md) · [Coverage report](recipes/report.en.md) |
| Code search | [Code search](recipes/search.en.md) · [Call sites](recipes/calls.en.md) · [Unused code](recipes/unused.en.md) · [Similar code](recipes/similar.en.md) · [TODOs and FIXMEs](recipes/todo.en.md) |
| Pull requests and review | [Explain a diff](recipes/diff.en.md) · [PR description](recipes/pr.en.md) · [Review checklist](recipes/review.en.md) · [Diff safety](recipes/secrets.en.md) |
| Git and releases | [Conflict plan](recipes/conflicts.en.md) · [Precommit](recipes/precommit.en.md) · [Commit message](recipes/commit.en.md) · [Release notes](recipes/changelog.en.md) |
| Performance and async code | [Slow code and N+1 queries](recipes/perf.en.md) · [SQL query plan](recipes/sql.en.md) · [Async code](recipes/async.en.md) |
| APIs and dependencies | [API changes](recipes/api.en.md) · [JSON and XML](recipes/config.en.md) · [Dependency upgrades](recipes/deps.en.md) · [Licenses](recipes/licenses.en.md) |

[When to use or skip each skill](recipes/README.md)

## Why skills instead of AGENTS.md

- To optimize Codex for everyday work, keep only shared rules in `AGENTS.md`.
- Codex uses progressive disclosure. It can discover a skill before loading its full instructions.
- When Codex selects the skill, it reads `SKILL.md`. You can also call it by name.
- This leaves more context for your work than including every recipe in every chat. [How Codex skills work](https://developers.openai.com/codex/skills/)

## How to install

1. **Chat** · [Copy the prompt](#start) and approve only the items you want across your projects.
2. **Terminal** · [Preview with the local script](docs/recipes.en.md#terminal). From a downloaded copy, run `python3 -I -B scripts/recipes.py plan --lang en --global logs`. Review the paths and undo command before running `enable`.
3. **With an installer** · English versions work with [`npx skills`](docs/recipes.en.md#npx) or [`$skill-installer`](docs/recipes.en.md#skill-installer).

> [!WARNING]
> Choose the skills first, read each `SKILL.md` and confirm the target folder. Even listing skills with `npx` can download and run third-party code. `$skill-installer` saves skills to your profile.

<details>
<summary>Install one or two selected skills using npx</summary>

Run **one** command at the project root only if you trust the installer. For log analysis alone

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs -a codex
```

For both log analysis and PR drafting

```sh
npx skills add Antyhc/codex-fit --skill codex-fit-analyze-logs --skill codex-fit-draft-pr -a codex
```

</details>

**Already installed?** [Compare your skills](docs/recipes.en.md#updates) with a fresh copy of the catalog. This check leaves your files untouched.

[Update selected skills](docs/recipes.en.md#update) · [Verify the result](docs/recipes.en.md#check)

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

[Open the real measurements](https://codex-fit.aheadiguana64.chatgpt.site/#en-usage-real) · [Repeat the test](docs/benchmark.md#run-en). Viewing saved results uses no model calls.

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
<summary><strong>Compatibility and verification · v2.1.0</strong></summary>

For the local Codex CLI and local chats in the app. Check each client version separately. Windows and WSL can have different settings.

[Verification results](docs/verification.md#english) · [Full guide](START.en.md) · [Design guidelines](docs/design.md#english) · [Automated checks](https://github.com/Antyhc/codex-fit/actions/workflows/verify.yml)

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://developers.openai.com/codex/skills/) · [MCP](https://learn.chatgpt.com/docs/extend/mcp) · [Changelog](https://learn.chatgpt.com/docs/changelog)

</details>

## Related projects

[OpenAI Skills](https://github.com/openai/skills) is OpenAI’s skills catalog. [Vercel Skills CLI](https://github.com/vercel-labs/skills) installs skills from GitHub.

---

[Roadmap](docs/roadmap.md#english) · [What’s new](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Report an issue](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.

**Topics** · `codex-skills` · `codex-recipes` · `openai-codex` · `codex-cli` · `agent-skills` · `optimize-codex` · `token-efficient-skills` · `agents-md` · `codex` · `ai-coding` · `developer-tools` · `prompt-engineering` · `code-review` · `debugging`
