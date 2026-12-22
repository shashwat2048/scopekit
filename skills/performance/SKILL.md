---
name: performance
description: Improve measured latency, throughput or memory.
---

**Scope** — Improve measured latency, throughput or memory. Skip when no symptom or performance goal exists.

Define the slow path, workload distribution, latency or resource metric and correctness invariant. Warm up consistently. Record runtime, data size, concurrency and baseline variability. Measure at the boundary the user experiences and isolate a dominant cost with a trace, query count, plan, component profiler or request waterfall.

Change one factor. Repeat the same inputs and report samples, median and a tail measure only with enough observations. Separate cold, warm and degraded behavior. Check memory, freshness, errors and transferred cost. For UI use the web quality reference when installed. Stop when the target is met or the next improvement lacks evidence. Never extrapolate a local microbenchmark to production.

**Done when** — Comparable before and after measurements plus a correctness check.
