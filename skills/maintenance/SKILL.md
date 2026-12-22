---
name: maintenance
description: Refactor code or change dependencies.
---

**Scope** — Refactor code or change dependencies. Skip when behavior is the primary change.

Inventory the public interface, call sites, generated outputs and behavior that must remain stable. Characterize the edge most likely to drift before changing structure. Move one responsibility at a time, separate format churn from behavior and avoid unrelated cleanups.

For dependencies identify direct and transitive users, the project's manager, pinned versions, support window, maintainers, license, update path, install scripts and runtime cost. Compare an existing capability against the candidate. Verify migration guidance against the relevant release and inspect the lock diff. Avoid upgrading unrelated packages. Run representative old and new caller checks. Report changed contracts explicitly.

**Done when** — Preserved contracts, scoped delta and relevant tests or compatibility evidence.
