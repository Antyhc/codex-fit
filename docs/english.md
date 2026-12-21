# Codex Fit · Quick start

[Русский](../README.md) · [Workflow](../START.md) · [Offline prompt builder](../Codex-Fit.html)

Use your local Codex in a project you work on. The workflow is written in Russian. Paste the following prompt to run it in English.

```text
Read the Codex Fit workflow at
https://raw.githubusercontent.com/Antyhc/codex-fit/main/START.md
Respond in English. Assess this machine and project without making
changes. Show the smallest useful plan, what can stay as is, how
you will test it, and how to undo it. Do not run downloaded scripts.
Apply only what I approve, then verify the outcome.
If the link is unavailable, ask for START.md as an attachment.
```

If your client cannot open links, attach [START.md](../START.md) directly. You can also download the HTML file and open it locally. The Russian-language page only prepares a prompt. It does not scan your computer or contact a remote service. The actual Codex session uses your account and its usage limits.

**What changes?** The initial review is read-only. Depending on your workload, Codex may suggest reusing an existing tool, selecting a single optional dependency or changing a short instruction. Review permissions, the source of each package and the rollback plan. No shared toolchain or administrator access is required.

**What can I measure?** Run `python3 -I -B examples/log_demo.py` from the repository root with Python 3.10+. It creates a 316,779-byte fixture in memory. A 59-byte JSON summary preserves every error count and ID requested. This compares bytes for one specific task. No model or billing metrics are involved.

**Undo** — ask Codex to read the saved change record, preview a targeted rollback, preserve later changes and repeat verification after approval. Without a change record, do not guess which packages or files to remove.

Independent community guide. The optional helper and examples use the Python standard library. No installer is needed to read the workflow.
