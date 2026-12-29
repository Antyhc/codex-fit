---
name: codex-fit-check-api-compatibility
description: Use to check backward compatibility of public functions and HTTP APIs after signature, request or response changes.
---

# API compatibility

**When** — you need to know whether an older client or caller will still work.

**Skip** — only internal code changes and the contract stays the same.

**How**
1. Confirm old and new versions. Compare public names, argument order, types, required fields, defaults and errors.
2. Check an old call or request against the new contract. For responses, inspect the old reader for nulls and new enum values.
3. Verify against a consumer or contract test. Separate confirmed breaks from risks to unknown clients. Do not send requests.

**Return** — up to 3 risks with field or function, affected client and compatibility option. Omit full schemas and live data.

**Check** — trace one fictional call through both versions and identify the first difference.

**Bad** — Any new field breaks the API.

**Good** — POST /cart now requires currency. A request without it passed v1 validation but fails in v2. Preserve the previous default.
