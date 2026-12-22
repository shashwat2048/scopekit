---
name: delivery
description: Assess a PR, release or migration rollout.
---

**Scope** — Assess a PR, release or migration rollout. Skip when an ordinary implementation needs only local tests.

Identify release scope, branch base, deployment units and user impact. For pre-commit work inspect staged changes separately from working-tree and new files. Check generated artifacts, dependency and configuration drift, meaningful test selection, accidental secrets and changelog impact. Summarize only supported evidence.

For deployment readiness enumerate old and new readers, schema and configuration compatibility, feature flags, rollout order and recovery. For migrations check realistic data volume, lock duration, resumable backfills and a tested recovery path. Define a canary signal, observation window, stop condition and owner. After an authorized deployment compare build identity, a safe smoke path, logs and indicators against baseline.

Draft a PR with intent, chosen approach, evidence, remaining risks and rollback. Do not stage, commit, push, open, deploy or merge without authorization for that action. Missing access is an unverified step.

**Done when** — Go or hold with evidence, reversibility and monitoring. No implicit publishing.
