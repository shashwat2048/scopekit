---
name: backend-systems
description: "Design, change, debug or review backend APIs, data, workers and webhooks, including Django/PostgreSQL and mobile contracts."
---

**Scope** — Change services, data or workers. Skip when the change is client-only.

Use only for the backend part of mixed work. For explanations, answer directly. For design, give options and a recommendation. For review, give evidence, impact and missing tests in severity order. Leave code untouched for these modes unless asked.

- Trace the relevant path from entry point to state change and tests. Search first. Follow other writers, signals and consumers when correctness depends on them.
- For behavior-neutral edits, keep the diff local and run the smallest useful check.
- For auth, money, retries, concurrency, schema, destructive changes or client contracts, open the relevant sections of [risk.md](references/risk.md) first. State the invariant and test a failure path.
- Reuse existing patterns. Prefer the simplest readable fix that preserves contracts. Validate input and authorization at trust boundaries. Bound queries and external calls. Keep secrets and personal data out of logs.
- For bugs, reproduce first when feasible. Verify the fix with a targeted regression test and relevant repo checks. Inspect the diff for unintended changes.
- Report the result, checks actually run and any material uncertainty. Skip boilerplate and repeated diffs.

For implementation or a deep review, consult [implementation.md](references/implementation.md) only when its checks apply. Inspect the actual Makefile, CI and package versions first. Look for existing focused tests, Ruff, mypy, Django checks, migration drift and migration linting. Never introduce or pin tools solely because a different repository used them.

For caches, jobs, operational risk or database design consult [systems](references/systems.md). Apply [Django and worker guidance](references/django.md) only for matching components.

**Done when** — Trace an invariant to its writers and verify success and failure paths.
