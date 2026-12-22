Trace the entry point through validation, authorization, service, persistence and side effects. Read one analogous flow and the nearest relevant test. Use a repo-provided map if useful. Identify the invariant before editing. Apply only relevant checks.

- Preserve API contracts and error semantics. Verify object-level access, tenant scope, nullability and boundary inputs. Keep logs free of secrets and sensitive payloads.
- For concurrent writes, identify competing paths and failure windows. Recheck mutable preconditions under the same transaction or guarded write. Use database constraints for uniqueness and consistent lock ordering where locks are needed. Atomic increments alone cannot deduplicate retries.
- For jobs and external calls, reason through duplicate delivery, timeouts, retries and partial failure. Use stable operation IDs when appropriate. In Django defer effects that require committed state with on_commit when appropriate. Use durable delivery if losing an effect after commit would violate the contract.
- For money, preserve units, precision, rounding, audit history and reconciliation. Test duplicate and out-of-order events.
- For schema changes, examine existing rows, locks, compatibility with old workers and safe rollout. Check migration drift and the repo's migration validation. Inspect query count or plans when changing hot reads.

Use the repo's test environment. For bug fixes reproduce or add a regression case when feasible. Exercise the primary path and most plausible failure. Verify concurrency with the relevant database engine and independent transactions where possible. Distinguish static reasoning from executed tests.
