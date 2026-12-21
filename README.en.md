**[← Русский](README.md)** · **English**　 | 　[Log demo](#demo) · [Apache-2.0](LICENSE)

# Codex Fit

Do you keep reminding Codex how to summarize a log or which test to run after editing a form? Save the habits you use everywhere and keep the website test in the website project.

**No repository download required.** Open Codex on your computer and send [one of the three prompts](#start). You get a plan first and decide which changes to approve. If your tools already cover the job, there may be nothing to install.

[Prompts](#start) · [Offline builder](#builder) · [Sample chat](#dialogue) · [Compatibility](#compatibility) · [Contributing](CONTRIBUTING.md#english)

**[Prompt v0.5.0](START.en.md)** · [Changes](CHANGELOG.md#english) · [Check your profile without a model](#profile)

<a id="builder"></a>
## Preview the request

Download [Codex-Fit.html](https://raw.githubusercontent.com/Antyhc/codex-fit/main/Codex-Fit.html). If the browser displays source code, use **Download raw file** on the [file page](Codex-Fit.html). Open the file locally and select **EN**. Start with **Report only**. Choose a scope and a task. The dark panel shows the limits that go into the prompt. Expand the full text under the buttons before copying.

| Mode | What goes into the prompt |
|---|---|
| Report only | Steps 1–3 and a hard stop after the plan. The builder omits the apply and rollback sections. |
| No installs | Approved settings changes only. No downloads, installs or updates. |
| Allow installs | A plan first and separate approval for every install. |

Use a fresh chat if your conversation is already long. Click **Copy prompt**, then paste it into local Codex. Buttons change the prompt. Your client controls actual permissions.

![The English offline builder set to Both and Logs and data](assets/builder-en.webp)

Both prompts are embedded. The page works offline, reads no project files and installs nothing. Sending a prompt to Codex uses your account limits.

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
Report the client version, its source and differences from the reference.
If rollback is uncertain, show only a redacted diff in chat. Do not edit files.
After edits, give me the rollback path or revision ID.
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
Report the client version, its source and differences from the reference.
If rollback is uncertain, show only a redacted diff in chat. Do not edit files.
After edits, give me the rollback path or revision ID.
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
Report the client version, its source and differences from the reference.
If rollback is uncertain, show only a redacted diff in chat. Do not edit files.
After edits, give me the rollback path or revision ID.
Do not run scripts from links. If inaccessible, ask for START.en.md.
```

> To review suggestions without changes, add **“Report only.”** If links are unavailable, attach [START.en.md](START.en.md) or paste its text. Save a copy if you need repeatable results. The main branch can change.

<a id="dialogue"></a>
## Did the rule work?

A condensed exchange from development, based on running both diagnostics on the same Linux test profile.

> **Question** · I can see AGENTS.md. Did Codex read and follow the rule?
>
> **Before, v0.3.0** · File found. Session unverified.
>
> **After, v0.4.0** · File found. The CLI sandbox failed with `NETLINK_ROUTE` while loading instructions. No JSON was returned. Loading is inconclusive and behavior remains untested.

This was a real diagnostic failure. Missing evidence does not mean that the rule is disabled. [Try the two-chat test](docs/session.md#english) to check behavior using synthetic data.

### A sample conversation

> **You** · I check logs in several projects. Only the website has a form with a Cancel button I keep forgetting to test.
>
> **Codex** · 1. I’ll work in your profile and the website only.
>
> 2. Client version — Codex CLI 0.172.0-alpha.2 from `codex --version`. It matches the reference version. You already have a log parser and a form test.
>
> 3. I can save a rule to return error counts and IDs in your profile, and a reminder to run the form test in the website project. I’ll check both on test data and keep separate undo records under `~/.codex-fit/undo/`.
>
> **You** · Just save the log rule for now.
>
> **Codex** · Profile only. The parser is ready and you chose the log rule. I’ll leave the website alone.
>
> **Codex after verification** · Found all three errors. The record is in `~/.codex-fit/undo/demo/global/`. To undo the rule, ask me to reverse the profile change using that folder.

This is an illustrative path. See the [sample record](examples/rollback/changes.md). If a private folder is unavailable, you can choose existing local history with a verified revision for every affected file. If uncertain, leave files untouched and show only a redacted diff in chat. Codex can miss a step. Review changes before attempting recovery.

<a id="demo"></a>
## Try the log example

From a copy of the repository, run `python3 -I -B examples/log_demo.py` or `py -3 -I -B examples/log_demo.py` on Windows with Python 3.10+. No packages or model calls are required.

```json
{"counts":{"E_IO":2,"E_Карта":1},"ids":[1,5000,10000]}
```

The [demo](examples/log_demo.py) creates 10,000 rows in memory. All three errors survive, including the last row. The original log is 316,779 bytes. The compact answer is 59 bytes. This measures text size. It does not measure tokens or subscription costs.

<a id="profile"></a>
## Check a local profile

Run `python3 -I -B scripts/profile.py --global` from your copy of this repository. On Windows use `py -3` in place of `python3`. Python 3.11+ can parse config.toml. With Python 3.10 and `-I`, the script uses [tomli](https://pypi.org/project/tomli/) if available. Otherwise it warns that the file could not be parsed. Nothing is installed automatically.

The summary identifies the likely global rules file, counts local SKILL.md files and summarizes MCP settings. For an optional CLI comparison, run the following in a neutral folder outside any repository, replacing the path with your own.

```sh
codex mcp list --json | python3 -I -B "/path/to/codex-fit/scripts/profile.py" --global --mcp-stdin
```

Keep the raw JSON private. Append `--check-mcp serena` to check a specific registration by exact name. The script prints counts and status flags without echoing the name. The CLI view can depend on the working directory. Check what actually loads and runs in a fresh chat. If you use Windows and WSL, run the script separately in each environment. Report-only mode should create no rollback folder.

A file marked `present` may be shadowed by AGENTS.override.md. Compare CODEX_HOME between your client and terminal. If a rule already requires a distinctive public reply prefix, run `python3 -I -B scripts/profile.py --global --check-prefix`. The interactive prompts are in Russian. Enter the expected prefix, try a neutral task in a fresh chat without naming it, confirm the conditions and enter only the start of the reply. A single observed match cannot prove its source.

If `codex debug prompt-input --help` works, you can also pipe `codex debug prompt-input` into the same profile command with `--prompt-stdin` instead of `--mcp-stdin`. Use a neutral directory and keep the raw output private. A `text_match` only indicates matching text in an instruction block. Unsupported formats or failed commands are inconclusive. Try the [two-chat check](docs/session.md#english). It requires manual review of both action histories for a positive result.

<a id="compatibility"></a>
## Compatibility and checks

Designed for local Codex CLI and local sessions in the Codex app on Windows, macOS and Linux. With WSL, SSH or cloud sessions, confirm which environment Codex can actually see.

Checked v0.5.0 on Linux with **Codex CLI 0.172.0-alpha.2** on December 21, 2026. We compared the profile summary with CLI output across two disposable repositories before and after each change and rollback. Servers stayed disabled. There is no need to install that specific build. Full model sessions, instruction loading in new chats, Windows, WSL, macOS and the desktop app remain unverified.

- Check a fresh chat in the target project and another one outside it using the same profile. A shared setting should be visible in both. A project rule should stay local. Then try a task without naming a tool.
- For MCP, review the program, its file and network access, and what it sends before approving. A local server can have broader permissions than you expect. Leave it off when permissions are unclear.
- To undo changes, give Codex the saved change record and the scope. Ask for a preview, preservation of later edits and a check in both folders.
- Check `codex --version`. If versions or clients differ, use Report only first and check local help and official docs before making changes. [Update both prompts and the offline file](CONTRIBUTING.md#english).

[Instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://developers.openai.com/codex/mcp/) · [Changelog](https://learn.chatgpt.com/docs/changelog)

[Report a bug or suggest a tool](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Contribute](CONTRIBUTING.md#english)

An independent community project. Code, instructions and illustrations are published under the [Apache License 2.0](LICENSE). Third-party tools retain their own licenses.
