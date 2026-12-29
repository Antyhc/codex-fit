---
name: codex-fit-test-form
description: Use to test a form or dialog in a browser after a UI change. Check successful submission, server errors and cancellation without saving.
---

# Test a form

**When** — you need to test form submission, errors and cancellation.

**Skip** — only layout matters or a submission could reach a live service.

**How**
1. Use synthetic data and a mock server. Skip submission if you cannot isolate it.
2. Submit valid input once and check for visible success. Simulate a server error on a separate attempt and check for an error message and retained input.
3. Enter new data and cancel. Check that the form closes or resets without saving.

**Return** — outcome for each case, steps for the first failure and any untested cases. Omit screenshots and raw network logs.

**Check** — compare the visible state and write request counts. Expect 1, 1 and 0 respectively.

**Bad** — The network log and screenshots of every step.

**Good** — Submit and cancel passed. A 500 response showed an error but cleared the email. Write counts — 1, 1, 0.
