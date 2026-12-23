# Measure the trade-off

There are two separate experiments. The first checks deterministic behavior and text size with no model calls. The second compares actual coding sessions. Only the first has been run for this release.

## Offline results

From the trusted toolkit root with Git and Python 3.10+ run `python3 -I benchmarks/run.py`. It creates a temporary practice project and prints JSON. Compare against [the saved output](offline.json).

| Project guide | UTF-8 bytes | Words | Characters |
| --- | ---: | ---: | ---: |
| Minimal | 1,744 | 252 | 1,738 |
| Frontend | 2,222 | 316 | 2,204 |
| Backend | 2,055 | 293 | 2,041 |
| Full stack | 2,264 | 320 | 2,246 |

The project guides above measured **348, 461, 423 and 473 tokens** respectively with a locally cached o200k_base vocabulary. Personal paths add four bytes apiece and had the same token and word counts. All eight guides stay below 2,400 bytes and 350 words. Run `python3 -I benchmarks/run.py --tokens` with optional tiktoken and a cached vocabulary to reproduce offline. Without a cache the tokenizer may fetch data. Default measurements require neither dependency nor network.

The 27 SKILL.md files including metadata total **56,687 bytes**. Reading the project guide and just the three suggested files in the race exercise would total **8,611 bytes** before their references. These are comparable text payloads. The 56,687-byte corpus is a hypothetical eager load, not the cost of an ordinary unconfigured session. The guide measurement excludes marker comments, other adapters, pre-existing instructions and client-added context.

The [48 routing cases](routes.json) are authored regression checks for mode, leading choice, risk and read-only handling. They include failures found during development. They do not predict a model's accuracy on new prompts. The fixture's map was 672 bytes and its focused lookup 65 bytes. For a tiny app the overhead of a map can outweigh reading a known file directly.

The [40 frontend cases](frontend.json) are a targeted development set, including several boundary cases outside UI. Each row gives the task, first workflow or null, read-only flag and expected guides. Compare `python3 -I /path/to/kit.py route "TASK" --profile fullstack --json` in each extracted release. Compare the first skill and read_only with columns two and three. Version 1.0.0 matched 15/40, version 1.1.0 matched 40/40. Version 1.1.0 also matches every guide list, checked without ordering. The old release had no such field. No held-out quality or cost comparison was conducted.

## Selected context in 1.2.0

The [23 separate cases](resources.json) check the first workflow, read-only flag, guide and catalog label, including cases that require neither. All 23 matched locally, alongside the original 48 and 40. The focused measurements use the first task for each distinct guide. They concatenate the project full-stack guide, selected SKILL.md files including metadata and all routed guide files. This excludes terminal formatting, catalog summaries, optional further reading and host prompts.

| Selection | Bytes | Words | o200k_base tokens | Token delta from 1.1.0 |
| --- | ---: | ---: | ---: | ---: |
| API | 4,338 | 615 | 879 | 0 |
| Race | 8,611 | 1,265 | 1,699 | 0 |
| Mobile | 5,964 | 844 | 1,211 | +43 |
| Critique | 4,992 | 715 | 996 | +28 |
| Taste Skill | 7,234 | 1,076 | 1,407 | New |
| Web Design Guidelines | 6,034 | 860 | 1,182 | New |
| Awesome DESIGN.md | 5,914 | 871 | 1,166 | New |
| Image to Code | 7,074 | 1,004 | 1,406 | New |
| Playwright CLI | 6,035 | 875 | 1,192 | New |

Mobile grew by 218 bytes and 28 words. Critique grew by 133 bytes and 10 words. The other five shared exercises were unchanged. These are local tokenizer measurements. No provider usage, performance or quality improvement is inferred.

## Matched agent runs

The [seven exercises](scenarios.json) provide tasks and evaluation criteria. Compare adding an endpoint function, fixing competing writers, a responsive component, UI critique with edits, search debugging, a refactor and project onboarding.

```sh
mkdir -p benchmark-private
python3 -I benchmarks/run.py --template > benchmark-private/results.csv
LAB="$(mktemp -d)"
python3 -I benchmarks/lab.py "$LAB/control"
python3 -I benchmarks/lab.py "$LAB/treated"
python3 -I kit.py install --target "$LAB/treated" --agents all
```

1. Use fresh directories for every task and replicate. Ensure no parent, personal or cached agent rules leak into the control. Run in isolated client profiles with the same tool permissions. Prefer randomized arm order and multiple pairs.
2. Hold model version, reasoning setting, user prompt, application files, runtime, tool budget, deadline and access constant. Use the identical application snapshot ID in both rows. Keep installation overhead as a separately reported setup measurement. Include map overhead when measuring cold onboarding.
3. Give only the same task to each agent. Score the acceptance criteria independently, preferably blind to treatment. Run `python3 -m unittest discover -s tests` in each application and task-specific checks. Starter tests alone cannot verify a solution. For UI tasks capture equivalent screenshots and interactions. For a race use a controlled interleaving with timeouts. Count changes to unrelated files excluding the installed adapters.
4. Fill the two rows for each pair in the CSV. Remove entire unused pairs. Use a unique pair ID for each replicate. Copy the same scenario, model, snapshot and conditions into both arms. Enter tests_pass and correct as 0 or 1. Use blank for unknown metrics. Include failed and timed-out runs. Do not silently discard failures.
5. Run `python3 -I benchmarks/run.py --compare benchmark-private/results.csv`. It rejects unmatched identities and duplicates. The output gives per-arm medians and the median paired difference, guided minus baseline. Binary outcomes use means. Each metric reports only pairs with both values.

Count reads from tool logs using normalized file paths. Repeat reads are reads after the first of the same unchanged content. Count tool invocations including failed calls. Time to locate ends when the responsible file and symbol are first identified. Total time includes verification. Use provider usage data and the actual billing schedule for cached and uncached input, output and additional charges. Record currency and date in conditions. Store aggregate observations locally. Never include raw prompts, credentials or source code in a public report.

No paid model comparisons, productivity multipliers or monetary savings are claimed.
