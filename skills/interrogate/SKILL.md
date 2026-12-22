---
name: interrogate
description: Stress-test a design or diff with reproducible evidence. Review only.
disable-model-invocation: true
---

**Scope** — Challenge a design or diff. Skip when ordinary self-review suffices.

The following portable defaults override any conflicting workflow steps below. Work solo unless the user explicitly requests parallel agents. Perform the same checks locally in sequence. Use only authorized project sources, no unrelated account data. Never switch providers or access secrets. If a named skill is unavailable, use its method directly and disclose missing evidence. In solo mode, skip the panel, worktrees and settings lookup. Independently check inputs, state transitions, races, and recovery. Use safe local evidence, list blocked scenarios separately and do not edit the project.

Use the adjacent in-your-own-words.md and arena.md as the referenced skills. Use only safe, isolated local checks. Never copy secrets, credentials, or ignored environments into worktrees. Keep the original project untouched. When reviewers or safe tests are unavailable, state which checks were blocked and separate unverified concerns from demonstrated failures. No verified findings does not establish correctness.

Local integration for this project takes precedence over upstream defaults. Read support files relative to this SKILL.md. In arena.md, referenced principles are adjacent principle-<name>.md files. Use the current reasoning level when poteto-mode is absent. Use only model choices already authorized for this project. Keep review solo unless the user explicitly requests a panel. Do not commit, push, contact live services, or read credentials. These are instructions, not a sandbox.

# Interrogate

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## Frame

The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. State the intent with the **in-your-own-words** skill, from the user's message, the commits, and the PR description. Ask the user when the intent is unclear.

## Optional parallel review, only on explicit request

For a requested panel only, run Phase A steps 3 and 4 and Phase B of the **arena** skill, with four changes. Read the `interrogate reviewers` line in place of `arena runners`. Copy the scope's uncommitted changes into each worktree. Spawn each adversary as a general-purpose subagent (`generalPurpose` in Cursor). In place of the arena task and rationale, give each adversary the scope, the intent, and this brief:

> Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repros in your own worktree. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

## Verify

Verify each finding per arena Phase F by rerunning its command. Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause.

Skip arena Phases C, D, and E. Adversaries find different failures, so the verdict keeps every verified finding, not one adversary's list.

## Output

- **Intent**: the restatement.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and the adversaries that found it. Say "no verified findings" when none survive.
- **Dropped**: for each adversary, the count of dropped findings and why.

**Done when** — Verified counterexamples and separate untested risks. No edits.
