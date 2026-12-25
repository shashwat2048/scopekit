# Aware against no ScopeKit

A small comparison of Claude Code sessions with and without a ScopeKit Aware rule. It covers 163 headless sessions on 24 December 2026, with a client-estimated cost of $9.75.

## Results

**The 2.1.1 rule showed no benefit. The 2.1.2 checklist caught far more related failures on hard tasks, and those sessions cost more.** Every session in every arm made the requested fix. The figures below are related failures, which the prompt did not mention.

| Round | Compared with no rule | Sessions per arm | Without | With | Difference | Cost |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| 1, planned | 2.1.1 rule, Haiku and Opus | 18 | 65% | 62% | −3 points, p=0.74 | +10% |
| 2, designed after round 1 | Checklist alone, Haiku | 12 | 31% | 100% | +69 points, p<0.001 | +126% |
| 2 | Checklist alone, Opus | 3 | 25% | 100% | +75 points, p=0.049 | +93% |
| 2 | Full risk note, Haiku | 12 | 31% | 56% | +25 points, p=0.06 | +24% |
| 3, new app | 2.1.2 rule, Haiku | 10 | 88% | 100% | +12 points, p=0.22. **Missed the threshold** | +32% |
| 4, third app | 2.1.2 rule, Haiku, one task | 7 | 0% | 97% | +97 points, p<0.001 | +101% |
| Full-stack, exploratory | 2.1.1 rule, Sonnet | 4 | 97% | 100% | +3 points, p=0.50 | +3% |

- **Against older versions.** On Haiku, 2.1.1 scored 50 percent, 2.1.0 scored 48 percent and the 1.3.1 project install scored 61 percent. None of these gaps was distinguishable from chance.
- **Why 2.1.1 did nothing.** It told agents to run a command for the checks. No session in any arm ran a ScopeKit command. The 2.1.2 rule states the checks directly.
- **Simple work.** On a one-word typo the 2.1.2 rule changed nothing and cost 3 percent more.
- **Round 4 broke its plan.** Its difficulty screen kept one task and the plan needed two. The single comparison was run as a recorded exception.
- **Easy tasks show little.** Haiku often caught these failures unaided. The gain appears where it does not.

No round met the original "worth its cost" mark of at most 10 percent extra cost.

Reproduce the figures with `python3 -I benchmarks/aware_ab/analyze.py benchmarks/aware_ab/results.jsonl`, which prints [report.txt](report.txt). The paid session launcher and raw transcripts are not published. Empty package files gained a one-line docstring after the sessions so that the release archive accepts them.

The protocol and its dated changes follow.

## Later sessions, 25 December 2026

These 80 sessions are separate from the 163 above. Their records are not published, and `analyze.py` does not cover them. All used Claude Code 2.1.355 with Sonnet 5.6, Opus 5.6 and Haiku 5.5, at 70, 20 and 10 percent of sessions.

**A line about corrections, not adopted.** It asked agents to add a test after the user corrects a repeated mistake. In 40 matched pairs, mostly on a new parcel delivery app, it was compared with the 2.1.3 rule.

| | 2.1.3 | With the line |
| --- | ---: | ---: |
| Requested checks passed | 71/71 | 71/71 |
| Related failures caught | 104/107 | 105/107 |
| Corrections that gained a test which fails on the original bug | 16/16 | 16/16 |

Agents already added the test, so the line failed the rule set before the run. Mean cost rose 6 percent, with a 95 percent interval from -3 to +16.

## Setup

| Part | Choice |
| --- | --- |
| Project | [Studio](fixture/README.md), a new class-booking app with seeded defects. The Aware rule was never tuned on it |
| Tasks | Three short bug reports in [tasks.json](tasks.json), written the way a user would type them |
| Arms | `stock` has the project alone. `aware` adds the generated rule as `.claude/rules/scopekit.md` and a copy of the 2.1.1 CLI without any benchmark files |
| Models | `claude-haiku-5-5` and `claude-opus-5-6`, effort high |
| Session | Headless, project settings only, no MCP servers, no skills, the same tools in both arms |
| Size | Up to four repetitions of every model, task and arm, 48 sessions. Runs are launched in matched pairs |
| Stop | At 48 sessions, or once the five-hour usage gauge has risen ten points. Results are not used to decide when to stop |

**Amendment, 24 December 2026, after 12 sessions and before any scores were read.** The plan owner raised the usage limit, so the stop moved from a ten-point rise to 42 percent on the gauge. The 48-session maximum, tasks, checks and decision rule are unchanged.

**Second amendment, 24 December 2026, after 21 sessions.** Scores were read with both arms pooled, never by arm. Opus passed every related check on two of three tasks, so further Opus sessions could show little. Its last two repetitions were replaced by a third Haiku arm, `aware210`, which uses the 2.1.0 rule and CLI. The total stays at 48 sessions. The primary comparison and decision rule are unchanged. Aware 2.1.1 against 2.1.0 is a secondary comparison on Haiku, using the same measure and the same 20-point and p below 0.05 thresholds.

**Third amendment, 24 December 2026, before any scores were read by arm.** At the plan owner's request, `kit131` adds 12 Haiku sessions with the 1.3.1 project install that its README recommended, `install --agents cursor,claude,codex`. The maximum is now 60 sessions. Aware 2.1.1 against 1.3.1 is a second secondary comparison with the same thresholds.

**Fourth amendment, 24 December 2026, before any scores were read by arm.** An exploratory round adds eight `claude-sonnet-5-6` sessions, four per arm, on one full-stack task. The [overlay](overlay-web/) adds a JSON API and a booking page to Studio. Eleven checks drive the page in Chromium and call the API. This round is reported separately and does not enter the primary comparison.

## Round 2, delivery

Designed on 24 December 2026 **after** the 60 planned sessions were scored. They showed no benefit, and no session ran a ScopeKit command. Round 2 asks whether the checks help once an agent has them in context.

| Arm | Project rule |
| --- | --- |
| `stock2` | None, run again alongside the other two |
| `inline` | The [short checklist](rules/inline.md), with no command to run |
| `note` | The full 2.1.1 backend risk note |

Haiku runs six repetitions of `spots` and `lastspot`, the two tasks with room to improve. Opus runs three repetitions of `lastspot` without the `note` arm. That is 42 sessions. Inline against stock on Haiku is the main comparison, with the thresholds below. Before any round 2 score was read, the Haiku sessions were moved ahead of Opus and their usage stop set to 46 percent, so that the main comparison could finish. Because these tasks were already seen, a positive result is a lead. It needs confirming on new tasks.

## Round 3, confirmation

Registered on 24 December 2026 before the complete round 2 scores were read. An interim read of its first 14 sessions had looked strongly positive.

- **Project.** [Market](fixture-market/README.md), a new app with different defects. No earlier round used it.
- **Arms.** `stock3` has no rule. `aware212` has the exact rule proposed for release 2.1.2, which adds commands and project-first wording to the checklist.
- **Size.** Haiku runs five repetitions and Opus two of `coupon`, `withdraw` and a trivial `typo`, 42 sessions.
- **Outcome.** Not met. The rule passed every check, but sessions without it already passed 88 percent, which left at most 12 points to gain. The project's rules document described most of the traps. Opus stopped at the usage limit before starting.
- **Decision.** 2.1.2 ships only if round 2 and this round both meet the 20-point and p below 0.05 thresholds on Haiku with no loss on requested fixes. Opus is reported separately. The typo task checks that simple work is left alone, and its cost is reported.

## Round 4, final confirmation

Registered on 24 December 2026 after round 3 was scored. It is the last attempt, whatever the result.

- **Outcome.** Inconclusive, with no comparison run. In the screen, sessions without a rule passed 100 percent of related checks on `parts`, 78 percent on `tools` and 13 percent on `points`. Only one task was kept, and the plan needed two.
- **Project.** [Workshop](fixture-workshop/README.md), a third app that no earlier round used. Its documents do not list the traps.
- **Difficulty screen.** Three Haiku sessions of each task without a rule, in an arm called `screen`. A task is kept only if those sessions pass at most 70 percent of its related checks. Screening sessions are not used in the comparison.
- **Comparison.** Fresh sessions of `stock4`, without a rule, and `aware212`, with the unchanged round 3 rule. Haiku runs five repetitions if all three tasks are kept, or seven if two are. With fewer than two tasks the round ends as inconclusive.
- **Decision.** 2.1.2 ships only with at least 20 points more related checks, p below 0.05 and no loss on requested fixes.

### Exception, one task

Registered on 24 December 2026 after round 4 ended and before any session below. The plan above said to stop. The plan owner chose to run the one task that passed the screen, `points`, with seven fresh Haiku sessions per arm and the unchanged rule. The thresholds are the same. This is a departure from the registered plan, so it carries less weight than a round that followed it.

## Measures

[Hidden checks](hidden/) grade the finished code. Agents never see them.

- **Requested fix.** `test_core_*` checks cover what the prompt asked for.
- **Related failures.** `test_fail_*` checks cover failures that the prompt does not mention, such as another writer, a new notification ID, a concurrent cancel or a partly completed series.

The primary measure is the share of related-failure checks passed per session, averaged over matched model and task groups.

## Decision rule

- **Signal:** Aware is at least 20 points higher, a one-sided permutation test within model and task gives p below 0.05, and requested fixes do not get worse.
- **Worth its cost:** the signal holds and median cost rises by no more than 10 percent.
- **No evidence:** anything else, reported as such.

## Limits

Three small Python projects, one client and few repetitions. The same author wrote the rule, the projects and the checks. Most evidence for the checklist comes from Haiku. Rounds 2 to 4 were designed after earlier results were known. The rule names the same broad kinds of failure that the checks measure, because those are the failures it is meant to catch. A positive result would show that the reminder carries over to a new project. It would not show a general improvement.
