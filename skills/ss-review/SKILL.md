---
name: ss-review
description: Review a change for regressions, missed edge cases and test gaps when requested or when the change is high risk.
---

**Scope** — Review changes and edge cases. Skip when a tiny edit only needs a diff check.

Establish the requested scope and base. Inspect the relevant diff, including staged and newly added files as applicable. Follow changed contracts to their consumers. Avoid unrelated cleanup.

1. State the behavior that must hold. Try to disprove it with one concrete input, state transition or interleaving. Prioritize by impact and likelihood.
2. For UI, trace one interaction through render, request, response and recovery. For backend, trace one request through permissions, persisted state and retries. For cross-stack work, compare actual payloads, error codes, nullability and cache refresh on both sides.
3. Seek evidence with a targeted check. Label unexecuted scenarios. A passing test that never reaches the changed branch is weak evidence.
4. For review-only requests, leave files unchanged. Lead with actionable findings ordered by severity, each with file and line, trigger, impact and suggested fix. If none, say so and identify material verification gaps.
5. For implementation or review-and-fix requests, correct confirmed in-scope defects, add a regression case when practical, rerun relevant checks and inspect the final diff. Stop when the requested behavior is verified or the remaining blocker is concrete.

**Done when** — Actionable findings ordered by severity with evidence. Respect review-only mode.
