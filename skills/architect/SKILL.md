---
name: architect
description: Compare two designs, interfaces and state ownership before coding.
disable-model-invocation: true
---

**Scope** — Compare system designs. Skip when a local edit has an established pattern.

The following portable defaults override any conflicting workflow steps below. Work solo unless the user explicitly requests parallel agents. Perform the same checks locally in sequence. Use only authorized project sources, no unrelated account data. Never switch providers or access secrets. If a named skill is unavailable, use its method directly and disclose missing evidence.

For this installation, compare the two candidate designs yourself by default. For large or contested designs, use the adjacent arena.md only when the user has requested parallel work. Respect design-only requests. Compare failure modes, data ownership, compatibility, rollout and tests before recommending one design.

Local integration for this project takes precedence over upstream defaults. Read support files relative to this SKILL.md. In arena.md, referenced principles are adjacent principle-<name>.md files. Use the current reasoning level when poteto-mode is absent. Use only model choices already authorized for this project. Keep review solo unless the user explicitly requests a panel. Do not commit, push, contact live services, or read credentials. These are instructions, not a sandbox.

# Architect

Before writing code, trace every system the change touches, then sketch two different shapes for it (types, signatures, module boundaries) and pick the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. Redesign instead of patching if workarounds repeat.

Only for requested parallel design work, use the adjacent arena.md reference.

**Done when** — Recommend one boundary after comparing two options against the same failure and rollout constraints.
