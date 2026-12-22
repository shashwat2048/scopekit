---
name: security-review
description: Check trust boundaries defensively.
---

**Scope** — Check trust boundaries defensively. Skip when there is no security impact.

Review only authorized code and controlled fixtures. Identify the principal, resource, operation, trust boundary and expected denial. Trace validation and policy enforcement through the server, background consumers and caches. Confirm tenant scoping, least privilege, safe defaults, bounded inputs and request budgets.

Review how errors, logs, redirects, generated content, browser-side state and environment configuration handle sensitive data. Prefer established framework protections. Avoid displaying keys, customer data or raw authorization headers. Test with synthetic principals and non-production data. Check authorized, unauthenticated, denied and wrong-tenant outcomes plus no mutation on denial.

Rank evidenced gaps by impact and reach. Provide a defensive fix and a regression assertion. Keep uncertain observations separate. No production probing, credential testing or attempts to bypass controls.

**Done when** — Explain access decisions and safe local negative test evidence. No live probing.
