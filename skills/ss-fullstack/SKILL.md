---
name: ss-fullstack
description: Implement or debug features spanning client and server, including API contracts, mutations, shared types and cache refresh.
---

**Scope** — Change a contract across UI and server. Skip when only one side changes internally.

For a new site, use the ss-frontend website workflow once and carry the chosen visitor action through both layers.

Trace one real interaction in both directions. Locate the UI event, client/query key, HTTP method, server handler, authorization, write, response, and rendered state. Scope to the affected packages. If the other side is missing, identify the unavailable contract and state assumptions.

1. Before code, compare method and path, authentication, IDs, units, fields, nullability, status codes and errors. Identify the authoritative schema and who generates clients. Check older deployed consumers and deployment order. Prefer additive transitions.
2. Use backend-systems for the affected service boundary. Load its risk reference only for applicable risks. Enforce access and invariants server-side. For duplicate submits or retries identify one operation, expected result and owner of deduplication.
3. Apply ss-frontend to the affected interaction. Update the source schema before using existing generators. Keep generated outputs scoped. Map server errors to actionable UI, preserve input, handle stale responses, invalidate the right data, and reconcile optimistic updates after failure.
4. Check both sides against the SAME representative success and failure examples. Test a permission failure and repeated action when relevant. Run focused checks per package. Exercise an integrated flow with safe local data if possible. Report contract changes, compatibility, commands and any unverified boundary.

For selective profiles, use the installed side of the contract. Fall back to these checks if either specialist is absent.

**Done when** — Verify one success and one failure across the same boundary with compatible consumers.
