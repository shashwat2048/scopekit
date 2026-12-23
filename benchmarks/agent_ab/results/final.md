# ScopeKit 1.3.0 benchmark conclusion

23 December 2026 · GitHub revision `b2d6cfeb46458be35a2343d0a449895b4db66a51` · Claude Code 2.1.355 · high effort

**Keep workflows optional and the native picker opt-in.** The standard project installation and stock produced the same core verdict on each of 77 matched repetitions. Estimated cost rose for all three models. The evidence supports a smaller default guide and targeted help for difficult cases. It does not establish general savings or better task completion.

The [offline size measurement](../../README.md) reproduced a drop from 2,264 to 598 bytes and 473 to 118 o200k_base tokens for the full-stack project guide. Adding the optional index brings 1.3 to 1,426 bytes and 313 tokens. This measures instruction text only. Total agent output rose in the standard comparisons.

## Matched project results

| Model | Stock solved | Standard install solved | Estimated cost change | Time change | Output token change |
|---|---:|---:|---:|---:|---:|
| claude-opus-5-6 | 30/30 | 30/30 | +4.4% | +6.8% | +6.5% |
| claude-fable-5-2 | 28/28 | 28/28 | +3.6% | −3.6% | +19.2% |
| claude-haiku-5-5 | 16/19 | 16/19 | +16.9% | +10.5% | +13.7% |

[All arms, paired differences and individual checks](measurements.md) use the same model, task and repetition on both sides. The changes above come from ratios of within-task medians, averaged geometrically with equal task weights. Time is the client duration. Cost is the client's API-equivalent estimate. The standard install cost more on 57 of 77 pairs and took longer on 51. These are descriptive results from a small pilot with repeated tasks.

Fable stock invoked the built-in code-review skill on all three reviews. Removing review from both sides changes the standard installation's time result to **7.9% slower** and its cost to **11.0% higher**. The apparent speedup depends on that task.

Native discovery exposed 27 ScopeKit skills in all 73 completed native sessions. Logs recorded zero explicit ScopeKit skill calls and zero kit.py shell mentions across all completed sessions. Tool arguments contained a workflow SKILL.md path in 0/78 standard, 8/73 native and 37/49 personal runs. This cannot establish which instructions were loaded automatically, read or followed. Native tied stock on Opus and Fable, and solved 13/15 against 12/15 for Haiku. One extra success on a partial sample is insufficient to change defaults. The personal arm used a machine-specific rule copied into the project. Fable completed only one such run.

## Where the tests found defects

- The 224 completed edits passed their visible suites. Hidden checks detected eight core failures, all on Haiku when two workers cancelled the same order. Stock and the standard install each missed three. Native missed two. On the seeded starting projects each of the eight edit tasks failed at least one core check despite passing visible tests.
- All 31 wallet fixes passed the requested top-up checks. **0/31** also handled a redelivered order payment under a new event ID. This was an extra check on a separate payment path. All 28 completed refund implementations passed their checks.
- All 31 checkout race solutions prevented overselling in the core cases. Only 18 preserved stock when a later order line failed. On the eight matched standard-install pairs the extra check passed 6/8 with ScopeKit and 2/8 on stock. Three of those four improvements came from Fable. Across all 77 matched pairs the full score improved five times and never fell.
- The 54 completed review and trace tasks left their monitored trees unchanged. Core success does not imply exhaustive coverage. For example the search checks measured behavior, and touching a test file did not prove a useful new regression assertion.

Prioritize checks for every writer of a shared invariant, repeated delivery under a different event ID, concurrent cancellation and failed multi-line checkout. Keep these checks in focused financial and concurrency guidance. Adding them to every task would impose overhead on the simple cases. A future independent evaluation should use more difficult tasks, varied repositories, rendered UI work and an actual 1.2 control before claiming an upgrade benefit.

## Counting and reproducibility

The interim report covered 223 runs. All 223 IDs and their exported fields matched the later records. The interim report counted two missing rubric verdicts as failures. **Use the [308-attempt export](attempts.jsonl) for final results.** Client results were cross-checked against the original streams for error state, answer, duration, cost and output tokens. The export omits answers, private paths, free-form failures and client logs.

Of 308 attempts, 30 hit usage limits, including six after tool use missed by the old filter. There were no timeouts. All 278 completed sessions were graded, with 270 core passes and eight failures. The completion count over all attempts was 278/308 and the verified solve count over all attempts was 270/308. No interrupted run received a correctness verdict. The client estimates total $98.49 for completions and $1.45 for interruptions, excluding judge calls. These are historical usage estimates, not invoices.

The [original rubric](../tasks.json) and hidden test manifests are unchanged. The finalizer reconstructs edit scores from individual checks, and requires every mandatory rubric item plus an unchanged tree for read-only work. It uses 43 saved judge verdicts and 11 additional offline assessments of saved answers. The latter had access to run metadata and are not blind. All ten pending reviews identified R1 and R2. Review `476981951b` missed partial-refund status (R5). Trace `0209d00529` described the required routing, inventory, transaction and outbox behavior but omitted explicit actor ID provenance, item validation and full subtotal arithmetic (T2–T4). All other pending items received credit. Excluding the three pairs with manual grades leaves the same core tie on the other 74 standard pairs.

This was one synthetic Python service on one client with one to three repetitions per condition. There was no live 1.2 arm, independent frontend task, cross-client trial or controlled cache experiment. Some workspaces were no longer available. The analysis rechecked stored test outcomes and control fixtures without replaying every generated edit. No additional model or judge calls were made.

## Separate routing evaluation

The [36 prompts](../router_holdout.json) include eight Orderdesk prompts. A workflow match requires at least one accepted suggestion, or zero suggestions when none was expected. Every case also checks read-only intent and six check high risk.

| Measure | Original revision | ScopeKit 1.3.1 |
|---|---:|---:|
| Workflow | 19/36 | 36/36 |
| Read-only intent | 27/36 | 32/36 |
| Explicit risk labels | 3/6 | 6/6 |
| All applicable fields | 15/36 | 32/36 |

The initial predictions are preserved in [baseline-routes.json](baseline-routes.json). Only the first evaluation was held out. The second is a regression check after examining the misses. Cases 9, 29, 30 and 35 ask for a cause or describe symptoms without requesting a repair. The router retains read-only intent in all four. The agent sessions used 1.3.0 and cannot measure any effect of the revised router.
