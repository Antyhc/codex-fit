# Codex Fit

**[Читать на русском →](README.ru.md)**　·　[Copy a prompt](#start)　·　[Offline builder](#builder)

Does Codex miss a rule, take too long or read the same file over and over? Pick a problem. Codex Fit helps you check the tools you already have and choose one useful next step. Review the plan before changing anything. If your setup works, keep it.

![Codex Fit. One prompt. You decide. One project or all of them.](assets/cover.svg)

<a id="start"></a>
## Try it in a new local chat

**No install or repository download required.** Copy this into Codex and add one task you do often. Start in an empty folder for a profile check.

```text
Global mode. Report only. Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Check my Codex profile and available tools. Stay out of my projects.
Show the client version, what works and one useful change, if any.
If you cannot read the guide, ask me to paste it. Stop at the plan. No writes or installs.
```

<details>
<summary><strong>Set up only the project I have open</strong></summary>

```text
Project only mode. Report only. Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Check this project. Leave my profile and other projects alone.
Show the client version, existing rules and a plan with verification and rollback.
If you cannot read the guide, ask me to paste it. Stop at the plan. No writes or installs.
```

</details>

<details>
<summary><strong>Separate my shared preferences from this project's rules</strong></summary>

```text
Both mode. Report only. Read https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.en.md
Give me separate plans for my profile and this project. Avoid duplicates.
Show the client version and how to verify and undo each change independently.
If you cannot read the guide, ask me to paste it. Stop at the plan. No writes or installs.
```

</details>

If Codex cannot open the link, paste [the guide](START.en.md) with your request or use the builder below.

<a id="dialogue"></a>
## What comes back?

![Example plan. Share log summaries across projects and check Cancel only in this app. No edits.](assets/plan-en.svg)

This example shows why scope matters. Put the log rule in your profile and it follows you between projects. Keep the button check in the app's `AGENTS.md` so it stays with that app. The version shown is illustrative.

<a id="builder"></a>
## Build a prompt for your work

**[Get the offline builder](Codex-Fit.html)** → **Download raw file** → open the saved HTML in a browser and select **EN**. The page works offline. Your prompt keeps the selected sections and shared safeguards. Expand it to see the exact text before copying.

![Offline builder with both scopes selected, log analysis and no installs](assets/builder-en.webp)

Choose **By problem** if you're hitting usage limits or Codex seems to ignore your rules. Choose **By task** for a specific check. A server may need two sample API requests. A form may need a submit and cancel test.

- **Report only** stops at the plan. When in doubt, keep this mode and copy the plan yourself.
- **No installs** allows approved settings edits. It forbids package managers, updates, downloads and PATH changes.
- **Allow installs** asks for approval for each installation. Check what any MCP server can read, run or send before approving it.

These are instructions for Codex. The builder cannot enforce them. Check the actions Codex requests. An unverified client version means **report only**. Without verified rollback, ask for a redacted diff in chat and leave files untouched.

<a id="profile"></a>
## Did the rule work?

Open a fresh chat inside the project and another outside it with the same profile. Give both the same task without mentioning the rule. A project rule should affect only the first chat.

Paste two project-only reports into **Compare without files** in the builder. It flags possible mistakes such as a proposal to edit your global profile. Inspect both action histories to see whether Codex opened the rules manually.

[Check your profile](docs/english.md) · [Check a project](docs/english.md#project) · [Run the two-chat test](docs/session.md#english) · [Review rollback](docs/english.md#rollback)

<details>
<summary><strong>Get a first suggestion without a model call</strong></summary>

From a downloaded copy, run `python3 -I -B scripts/profile.py --global` with Python 3.10+. On Windows use `py -3` instead of `python3`. Look for the source, reason and suggested test in `next_check`. The explanations are in Russian.

For [one project](docs/english.md#project), replace `--global` with its path. This scans names and metadata by default. On Node projects, `--package-json` allows a local read of the root manifest. No package scripts run. You can describe the finding to Codex in your own words.

</details>

<a id="demo"></a>
<details>
<summary><strong>Example · Find three errors in 10,000 log entries</strong></summary>

Run `python3 -I -B examples/log_demo.py` from a local copy. On Windows use `py -3` instead of `python3`.

```json
{"counts":{"E_IO":2,"E_Карта":1},"ids":[1,5000,10000]}
```

The [demo](examples/log_demo.py) generates 316,779 bytes in memory. The 59-byte summary retains the error counts and IDs, including the final entry. Token use and cost were not measured.

</details>

<a id="compatibility"></a>
<details>
<summary><strong>Compatibility and verification · v0.7.0</strong></summary>

For local Codex CLI and local sessions in the Codex app. Check `codex --version` and the app version separately. If they differ from the reference, use Report only and verify the relevant options in local help and the official docs. If you use both Windows and WSL, check each profile separately.

On December 27, 2026, we checked disabled MCP registrations and rollback in two temporary Linux repositories with CLI 0.172.0-alpha.2. We tested 216 builder combinations at widths from 320 to 1120 pixels and used synthetic replies to check warnings.

In the test profile, `--probe-cli` identified the version and reported `prompt_unavailable` for `debug prompt-input`. Fresh chat rule loading, live model behavior, Windows, WSL, macOS and the desktop app remain unverified.

[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://developers.openai.com/codex/mcp/) · [OpenAI changelog](https://learn.chatgpt.com/docs/changelog)

</details>

---

[Roadmap](docs/roadmap.md#english) · [Changes](CHANGELOG.md#english) · [Contributing](CONTRIBUTING.md#english) · [Issues](https://github.com/Antyhc/codex-fit/issues/new/choose) · [Apache-2.0](LICENSE)

Independent community project. Third-party tools keep their own licenses.
