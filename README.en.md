**[← Русский](README.md)** · **English**　 | 　[Log demo](#demo) · [Apache-2.0](LICENSE)

# Codex Fit

Do you keep reminding Codex how to summarize a log or which test to run after editing a form? Save the habits you use everywhere and keep the website test in the website project.

**No repository download required.** Open Codex on your computer and send one of the prompts below. You get a plan first and decide which changes to approve. If your tools already cover the job, there may be nothing to install.

[Prompts](#start) · [Offline builder](#builder) · [Sample chat](#dialogue) · [Compatibility](#compatibility) · [Contributing](CONTRIBUTING.md#english)

<a id="start"></a>
## Where should the settings apply?

### All projects on this computer

An empty folder is fine. Add one sentence about your work, such as “I write Python, maintain a C# library and often read large logs.”

```text
Help me set up Codex in Global mode. Read
https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Review my personal profile without scanning or changing projects.
Show what would help and how to undo each change. Wait for my choice,
apply only the items I approve and check the result in two folders.
Do not run scripts from links. If inaccessible, ask for START.en.md.
```

Shared defaults apply in new sessions that use the same local profile. Individual projects can add their own rules.

### One project

Open the root of the project you want to configure.

```text
Help me set up Codex in Project only mode. Read
https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Leave my profile and other projects untouched. Explain your plan
and how to undo it. Wait for my approval. Apply only selected changes
and verify that they stay in this project.
Do not run scripts from links. If inaccessible, ask for START.en.md.
```

### Shared defaults and project rules

Open the project that needs its own settings.

```text
Help me set up Codex in Both mode. Read
https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Make separate lists for the profile and this project. Show how to undo
each part. Wait for my choice, apply only approved items and check
the result in two independent folders.
Do not run scripts from links. If inaccessible, ask for START.en.md.
```

> To review suggestions without changes, add **“Report only.”** If links are unavailable, attach [START.en.md](START.en.md) or paste its text. Save a copy if you need repeatable results. The main branch can change.

<a id="builder"></a>
## Prefer buttons?

Download [Codex-Fit.html](https://raw.githubusercontent.com/Antyhc/codex-fit/main/Codex-Fit.html). If the browser displays source code, use **Download raw file** on the [file page](Codex-Fit.html). Open the file locally, select **EN**, choose a scope and a task, then click **Copy prompt**. Paste it into your local Codex chat.

![The English offline builder set to Both and Logs and data](assets/builder-en.webp)

Both prompts are embedded. The page works offline, reads no project files and installs nothing. Sending a prompt to Codex uses your account limits.

<a id="dialogue"></a>
## A sample conversation

> **You** · I check logs in several projects. Only the website has a form with a Cancel button I keep forgetting to test.
>
> **Codex** · I can add a personal rule to return error counts and IDs. For the website I can add a reminder to run the existing form test. No new packages are needed.
>
> **You** · Just save the log rule for now.
>
> **Codex** · I’ll keep it in your profile and check it on a sample log. The website files will stay as they are.

<a id="demo"></a>
## Try the log example

From a copy of the repository, run `python3 -I -B examples/log_demo.py` or `py -3 -I -B examples/log_demo.py` on Windows with Python 3.10+. No packages or model calls are required.

```json
{"counts":{"E_IO":2,"E_Карта":1},"ids":[1,5000,10000]}
```

The [demo](examples/log_demo.py) creates 10,000 rows in memory. All three errors survive, including the last row. The original log is 316,779 bytes. The compact answer is 59 bytes. This measures text size. It does not measure tokens or subscription costs.

<a id="compatibility"></a>
## Compatibility and checks

Designed for local Codex CLI and local sessions in the Codex app on Windows, macOS and Linux. With WSL, SSH or cloud sessions, confirm which environment Codex can actually see.

Tested on Linux with **Codex CLI 0.172.0-alpha.2** on December 21, 2026. We checked MCP configuration visibility in two disposable repositories and reversed the test changes. Servers stayed disabled. There is no need to install that specific build. Full model sessions, instruction loading in new chats, Windows, macOS and the desktop app remain unverified.

- Check a fresh chat in the target project and another one outside it using the same profile. A shared setting should be visible in both. A project rule should stay local. Then try a task without naming a tool.
- For MCP, review the program, its file and network access, and what it sends before approving. A local server can have broader permissions than you expect. Leave it off when permissions are unclear.
- To undo changes, give Codex the saved change record and the scope. Ask for a preview, preservation of later edits and a check in both folders.
- When the configuration format changes, start with `codex --version` and a report-only review. [Update both prompts and the offline file](CONTRIBUTING.md#english).

[Instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://developers.openai.com/codex/mcp/) · [Changelog](https://learn.chatgpt.com/docs/changelog)

[Report a bug or suggest a tool](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Contribute](CONTRIBUTING.md#english)

An independent community project. Code, instructions and illustrations are published under the [Apache License 2.0](LICENSE). Third-party tools retain their own licenses.
