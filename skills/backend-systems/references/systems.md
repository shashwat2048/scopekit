# Data, reliability and operations

Select the section that corresponds to an observed risk. Treat constraints and failure semantics as the architecture.

## Data ownership

Specify entity identity, ownership, uniqueness, cardinality, nullability, retention and delete behavior. Normalize authoritative facts first. For denormalized projections name the writer, rebuild procedure and allowable lag. Enforce invariants in constraints where possible. Choose an index from actual filters, joins and ordering. Check cardinality, plan, write amplification and query counts at more than one batch size. Bound pagination with a stable tie breaker. Preserve a consistent snapshot when the contract requires it.

## Consistency and delivery

Identify every writer, including reconciliation, callbacks and scheduled repair. Order locks consistently. Use atomic guarded mutations and check the affected-row count. Tie idempotency to the business operation, payload and retention window. Confirm duplicate and conflicting payload behavior. Never depend on a queue's claim of exactly-once execution for irreversible side effects. Persist outbound work durably with the state transition when loss is unacceptable. Reconcile ambiguous provider results before attempting them again.

## Caching

State the source of truth and freshness budget. Include tenant, authorization scope, locale and representation version in cache keys when relevant. Invalidate on commit, consider a stale reader repopulating after invalidation, and test cold, expired, concurrent miss and outage paths. Bound negative caching. Use jitter or request coalescing to prevent synchronized loads. Never let the cache alone decide financial correctness or authorization.

## Overload and visibility

Bound per-actor and tenant rates, payloads, queue depths, concurrency and expensive calls. Define the policy for unavailable rate-limit storage. Return actionable retry information. Budget deadlines across hops, avoid nested retries, add randomized backoff and limit attempts. Isolate failed jobs, document replay and keep recovery idempotent. Track structured event type, operation ID, latency, retries and failure classification. Keep identifiers out of high-cardinality metric labels and redact sensitive values. Compare error rates, queue age, saturation and business invariants with the pre-change baseline.
