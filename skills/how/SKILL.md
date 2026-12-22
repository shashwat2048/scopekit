---
name: how
description: Explain runtime flow, ownership and layers from code.
disable-model-invocation: true
---

**Scope** — Trace behavior or ownership. Skip when the question asks for historical reasons.

The following portable defaults override any conflicting workflow steps below. Work solo unless the user explicitly requests parallel agents. Perform the same checks locally in sequence. Use only authorized project sources, no unrelated account data. Never switch providers or access secrets. If a named skill is unavailable, use its method directly and disclose missing evidence.

# How

Explore the codebase to answer "how does X work?" questions.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

Only if delegation was explicitly requested, spawn one read-only general-purpose subagent that explores and explains in one pass: `Task` with `subagent_type: generalPurpose` and `readonly: true` in Cursor, `Agent` in Claude Code (`subagent_type: general-purpose`), `task` in OpenCode (`subagent_type: general`), `spawn_agent` in Codex. If your harness has no subagent tool, as in Pi without an extension, do the exploring and writing yourself. Give it the user's question and this brief:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. You have read-only access to the codebase.

## 2. Present

Present your own explanation or the authorized subagent’s output. Light edits for clarity or context from the conversation are fine. Do not substantially rewrite it.

**Done when** — Read-only walkthrough anchored to real paths and an example input.
