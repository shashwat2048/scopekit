# Backend field guide

Begin with the request, the state owner and one adjacent test. The [service workflow](../skills/backend-systems/SKILL.md) is language-independent. Consult only the relevant sections of [implementation](../skills/backend-systems/references/implementation.md), [risk](../skills/backend-systems/references/risk.md), [systems](../skills/backend-systems/references/systems.md) or [Django and workers](../skills/backend-systems/references/django.md).

## Example 1 · Concurrent reservation

> Two requests can reserve the last available seat. Reproduce it in a local test, fix the cause, preserve the public response and check replay after a timeout.

Trace every writer, including retries, cancellation and repair. State the invariant first. One unit cannot create two active reservations. Make two independent writers compete at a controlled point. Record outcomes, committed quantity and number of effects. A sleep alone rarely makes a useful regression test.

Compare a conditional decrement with a locked read and update. Count affected rows, keep the transaction short and protect duplicate business operations with durable uniqueness where needed. A relative update alone cannot identify a replay. Verify success, contention, duplicate identity, conflicting payload, rollback and exhaustion against the relevant store. Explain what a simplified in-memory demonstration leaves unverified.

For inventory, race two cancellations of the same order against a late payment failure. Guard the state transition and release stock in one transaction. Assert one release, the final order state and the committed stock count. Fail the second line of a multi-item checkout and verify that the first reservation rolls back. Replay a wallet payment with another event ID and assert one ledger entry and one balance change for that payment.

## Example 2 · API plus UI

> Let a customer edit their shipping label. Reject unauthorized changes. Preserve input after a failed save. Keep old clients working.

Use [ss-fullstack](../skills/ss-fullstack/SKILL.md). Select a representative success and validation error. Trace UI event, serializer, object permission, mutation, response, client caching and focus. Compare null and missing, version compatibility and repeated submissions. Exercise an authorized and denied actor using local fixtures. Avoid logging private addresses.

## Example 3 · Production readiness

> Review only. Can this large table gain a required column without interrupting deployed writers?

Use [delivery](../skills/delivery/SKILL.md). Establish old and new read and write paths. Separate expansion, backfill, validation, enforcement and cleanup. Check generated SQL, table size, locks, restart behavior and the point beyond which code rollback is insufficient. Include rollout signals, a stop condition and missing evidence. Do not migrate a shared environment as part of this review.

## Verification by stack

| Area | Good evidence |
| --- | --- |
| Django / PostgreSQL | Existing focused tests plus independent connections for locking behavior. Compare query counts over more than one page size. Inspect migration drift separately from SQL and rollout risk |
| Workers / Celery | Retry after a committed write, loss before dispatch, timeouts after provider success and a bounded failure path |
| Redis | Cache-miss behavior, stale reader after invalidation, TTL, outage and tenant isolation. Authoritative data still decides invariants |
| Money | Explicit units and rounding, one immutable effect per operation, balance reconciliation after duplicate delivery and repair |
| Other stacks | Match the same invariants to the project's actual persistence, messaging, tracing and test primitives |

Check the project's CI, Makefile and dependency versions. Use existing static checks, tests and migration tooling. Do not copy another project's toolchain wholesale. A local code review cannot certify production readiness.
