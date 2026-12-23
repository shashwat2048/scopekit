# Backend risk checks

Use the sections that apply. Follow project conventions and the installed framework version.

## Money, retries and concurrent writers

- Define the business operation and its uniqueness scope. Two event IDs may represent one settlement. Verify signatures before accepting webhook data. Reject conflicting reuse of a key. Make replay return a consistent result.
- Enforce uniqueness in the database. Persist the deduplication decision and business mutation together. A row lock cannot lock a missing row. Choose a guarded update with an affected-row check, or lock existing rows in a consistent order inside a short transaction.
- Use currency-aware minor units or Decimal with explicit rounding. Preserve ledger history. Assert the net balance and number of entries after duplicate, simultaneous, failed and out-of-order attempts.
- For stock and order state, guard the status transition and release stock in one transaction. Race two cancellations against a late payment failure and assert a single release. Fail a later order line and assert that earlier reservations roll back.
- For Django locking tests, use TransactionTestCase or equivalent with independent database connections and synchronization on PostgreSQL. A normal TestCase can hide transaction errors.

## Jobs and external calls

- Keep network calls outside database transactions. Django on_commit avoids publishing on rollback but a crash can still lose the handoff. If loss is unacceptable, persist work in the same transaction and dispatch with retries. Deduplicate at the consumer or provider.
- Test rollback, crash after commit, timeout after remote success and retry exhaustion. Reconcile uncertain outcomes before repeating a charge. Set deadlines and bounded retries with jitter for safe operations. Cap expensive calls.

## Authorization and privacy

- Trace object ownership, tenant isolation and actor permissions across HTTP and async paths. Test a second tenant and a denied actor. Limit inputs, redact errors and logs, constrain user-controlled outbound destinations. Use non-sensitive correlation IDs.

## Schema, mobile clients and performance

- Check old readers and writers, released clients, missing fields, nullability, enum values, status codes and defaults. Exercise old payloads and responses. For breaking changes, expand first, backfill in resumable batches, then constrain or remove once consumers migrate.
- Review generated SQL, locks, rollout and rollback. Check migration drift separately. For large PostgreSQL tables consider concurrent indexes outside atomic migrations. Verify hot-path query counts or plans before adding indexes.
