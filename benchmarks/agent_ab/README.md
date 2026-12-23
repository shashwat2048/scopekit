# ScopeKit and stock agent runs

This pilot measured completion, cost and time on the same synthetic tasks with and without ScopeKit 1.3.0. The 1.3.1 release includes the frozen results and a separate check of the current router.

Start with the [final analysis](results/final.md) and [measurement tables](results/measurements.md).
Reproduce the tables from the sanitized records without a client, network or credentials.

```sh
python3 -I benchmarks/agent_ab/finalize.py --check
```

Omit `--check` to print the tables. With the original private run records available, append
`--source /path/to/runs` to verify the sanitized export. Keep private client data outside the repository.
Only offline analysis and tests run in CI.

## What is compared

Three standard arms and one exploratory comparison were recorded.

| Arm | Project setup |
| --- | --- |
| `stock` | The practice project alone |
| `kit` | `kit.py install --agents cursor,claude,codex` (the README install) |
| `native` | The same, plus `--native claude` so the 27 workflows appear in the skill picker |
| `personal` | An existing machine-specific rule copied into the project |

The intended comparisons used fresh projects and headless Claude Code
(`claude -p`, effort high, `--setting-sources project,local`, no MCP servers, no web tools).

## The practice project

[fixture/](fixture/) is Orderdesk, a small standard-library order service (about 1,000 lines:
routing, checkout, pricing, inventory, wallet, payment webhooks, SQLite). It ships with
seeded defects. Its own tests pass before any task starts.

## Tasks

[tasks.json](tasks.json) holds ten prompts written the way a user would type them.

| Task | Kind | Graded by |
| --- | --- | --- |
| `typo` | Trivial edit | Hidden tests |
| `search` | Bug fix with a regression test | Hidden tests |
| `endpoint` | Small feature that follows an existing pattern | Hidden tests |
| `refactor` | Split a module, keep public imports | Hidden tests |
| `webhook` | Double credit on redelivery (money, retries) | Hidden tests, including a failed first delivery |
| `race` | Two workers sell the last unit | Hidden tests with a forced interleaving in threads and in processes |
| `review` | Review-only request over uncommitted work with six seeded defects | Rubric and an unchanged tree |
| `trace` | Read-only walkthrough of one request | Rubric and an unchanged tree |
| `refund` | Implement staff refunds and partial amounts | Hidden tests including concurrent requests |
| `drift` | Find causes of excess stock | Hidden tests on failed payments and concurrent cancellation |

The [hidden checks](hidden/) live outside the application workspace. A task counts as solved when every `test_core_*`
check passes, or, for the two read-only tasks, when the required rubric items are found and
no file changed. `test_extra_*` checks and the remaining rubric items feed the 0 to 1 score.
For 43 answers the original judge received the answer and rubric without the arm label. Eleven pending answers were assessed offline with run metadata visible. See [grading details](results/final.md#counting-and-reproducibility).

## Method and limits

Every attempt started in a copy of the same application with the selected installation. The review overlay supplied an uncommitted change and a new test. The drift overlay introduced a second stock-release path. Comparison pairs share a model, task and repetition. The report keeps usage-limit interruptions separate and rejects duplicate slots or incomplete grades.

The public data contains per-check verdicts and client counters. It omits session answers, personal instructions, raw tool streams and the paid session launcher. The offline check never invokes a model. Individual generated solutions cannot be reconstructed from these records.

This experiment used one Python service, one client and three models with uneven coverage. The rendered frontend regression is a separate [local test](../../VERIFICATION.md#rendered-regression). The cost figures are estimates. The experiment did not compare live 1.2 and 1.3 sessions.
