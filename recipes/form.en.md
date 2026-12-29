---
name: codex-fit-test-form
description: Test a form or UI in a browser for submission, errors and cancellation.
---

# Test a form

**When** — a form, dialog or submit handler changes.

**How**

1. Use synthetic data and a mock server. Skip submission if you cannot isolate it.
2. Submit valid input once and check for visible success. Simulate a server error on a separate attempt and check for an error message and retained input.
3. Enter new data and cancel. Check that the form closes or resets without saving.

**Return** — outcome for each case, steps for the first failure and any untested cases.

**Check** — compare the visible state and write request counts. Expect 1, 1 and 0 respectively.
