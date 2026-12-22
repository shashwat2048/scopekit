---
name: verification
description: Design tests and regression coverage.
---

**Scope** — Design tests and regression coverage. Skip when one existing test directly covers the change.

Convert the request to a falsifiable property. Choose the cheapest check that actually crosses the boundary at risk. Use a pure test for deterministic logic, a real local database for constraints and isolation, a contract fixture for schema drift, or a rendered interaction for browser behavior.

Cover a success, the most likely failure and, when appropriate, a replay, denied actor, boundary value or interrupted transition. For stateful systems sketch events, allowed states, invalid transitions and terminal states. Control time and concurrency without sleeps. Test externally visible effects and avoid replacing the behavior under test with mocks.

When feasible show that the test fails on the old behavior and passes on the fix. Record commands and observed outcomes. Maintain one repeatable local check for future changes, update outdated assumptions and expose untested branches. Never weaken a failing assertion merely to obtain green output.

**Done when** — Risk-to-check mapping, results and material gaps.
