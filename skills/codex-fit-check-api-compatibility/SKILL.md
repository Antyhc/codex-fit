---
name: codex-fit-check-api-compatibility
description: Use to check backward compatibility after a request, response or public API signature changes.
---

# API compatibility

**When** — you need to know if an older client will still work.

**Skip** — only the internal implementation changed.

**How**
1. Compare old and new contracts. Identify the client and server versions in scope.
2. Check if the new server accepts old requests and old clients can read new responses. Check required fields, types and allowed values.
3. Find a consumer or contract test. Without one, mark the risk as possible. Do not send requests.

**Return** — up to 3 risks with field, affected client and compatibility option. Omit full schemas and live data.

**Check** — give a minimal fictional example to check against both versions.

**Bad** — Every edit in the specification.

**Good** — POST /cart now requires currency. An old client sending {"items":[1]} fails the new schema. Keep the previous default.
