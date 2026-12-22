---
name: diagnose
description: Isolate a failure or flaky result.
---

**Scope** — Isolate a failure or flaky result. Skip when the fix is a known typo.

Freeze one concrete symptom with inputs, version and expected behavior. Preserve a minimal failing example if safe. Reproduce against the nearest supported local entry point. When reproduction fails, distinguish environment differences from hypotheses.

Rank two explanations by evidence. Identify the first boundary where the actual value, owner, order or timestamp diverges. Choose a single observation that distinguishes the explanations. For intermittent failures control the clock, interleaving or random seed and record frequency. Limit logging to sanitized fields and remove local probes.

For a fix request change the cause, rerun the original reproduction and one neighboring case. For investigation only, report the shortest causal chain and remaining uncertainty. Do not tune timeouts to silence an unexplained race.

**Done when** — Reproduction, first divergence, regression check and remaining uncertainty.
