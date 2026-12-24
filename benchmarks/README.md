# Measure the trade-off

The [Aware benchmark](aware_ab/README.md) compared 2.1.x personal rules with plain Claude Code sessions. The 2.1.1 rule showed no benefit. The 2.1.2 checklist caught more related failures on hard tasks at a higher cost.

The [Orderdesk pilot](agent_ab/results/final.md) compared existing Claude Code sessions against stock. The standard installation tied on all 77 matched core verdicts, with higher estimated cost on each model. The [measurement tables](agent_ab/results/measurements.md) include incomplete arms and a separate routing evaluation. Reproduce them with `python3 -I benchmarks/agent_ab/finalize.py --check`.

The offline results below measure text and deterministic behavior without model calls.

## Offline results

Standalone 2.0.0 adds no persistent instructions. The guide measurements below apply to optional installations. The new `focused` profile has four workflows and a 211-byte index. Previous profile measurements and the 1.3.0 session results are unchanged.

Run `python3 -I benchmarks/run.py` from the trusted toolkit root with Git and Python 3.10+. The runner builds a disposable practice project. CI adds `--check` to compare the parsed report with [offline.json](offline.json). The default run uses no network or extra packages. For token counts, `--tokens` uses optional tiktoken with o200k_base and may download vocabulary on a cache miss.

Every 1.3 project guide is **598 UTF-8 bytes, 83 words and 118 tokens**. The personal path adds four bytes with unchanged word and token counts. Both scopes share the 800-byte and 100-word limits. The table compares the 1.2.0 project guide alone with the optional profile-specific lookup in 1.3.1.

| Profile | 1.2 guide bytes | 1.2 words | 1.2 tokens | 1.3 index bytes | 1.3 guide + index bytes | 1.3 guide + index tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Minimal | 1,744 | 252 | 348 | 184 | 782 | 162 |
| Frontend | 2,222 | 316 | 461 | 746 | 1,344 | 294 |
| Backend | 2,055 | 293 | 423 | 573 | 1,171 | 254 |
| Full stack | 2,264 | 320 | 473 | 828 | 1,426 | 313 |

The full-stack index alone was 3,390 bytes in 1.2.0. A known workflow needs no index lookup. The 27 available SKILL.md files total 56,785 bytes including metadata. The discovery section counts available files under `references/` separately. Neither count implies a host loads those files.

**Adapter sizes** include the actual managed markers, excluding separators outside them and pre-existing user text. A single project block is 643 bytes. Cursor and Codex share that one AGENTS block. When configured alongside it, Claude, Gemini and Copilot each get a conditional pointer of 234 bytes. If a client sees only that pointer and needs CORE, the two texts total 832 bytes. A personal marked block is 647 bytes. Cursor and generic personal files are unmarked at 602 bytes each. Use the relevant paths for the client being tested. Picker metadata, nested rules and UI preferences vary by host.

## What a task could read

These examples concatenate the project core, selected workflow files including metadata, and selected guides. The first-use example also reads the index. They exclude adapter markers, formatting, terminal output, catalog summaries, further references and host prompts. Values use local tiktoken 0.14.0 and the same vocabulary on both releases.

| Full-stack selection | Bytes | Tokens |
| --- | ---: | ---: |
| Local variable rename, guide alone | 598 | 118 |
| Wallet replay review | 4,244 | 835 |
| API | 2,672 | 524 |
| Race | 6,945 | 1,344 |
| Mobile | 4,298 | 856 |
| Critique | 3,326 | 641 |
| Taste Skill | 5,568 | 1,052 |
| Web Design Guidelines | 4,368 | 827 |
| Awesome DESIGN.md | 4,248 | 811 |
| Image to Code | 5,408 | 1,051 |
| Image to Code with first index lookup | 6,236 | 1,246 |
| Playwright CLI | 4,369 | 837 |

The [48 general](routes.json), [40 frontend](frontend.json), [23 resource](resources.json) and [16 adaptive](adaptive.json) cases all matched. The last group checks the task, file hints, ordered skills, risk, read-only intent and guide keys. These are authored examples with known answers. They do not estimate performance on new prompts. The practice map was 672 bytes and the focused symbol lookup was 65 bytes. For a known file it can be cheaper to skip both.

## Separate seven-task protocol

The [seven exercises](scenarios.json) provide tasks and evaluation criteria. Compare adding an endpoint function, fixing competing writers, a responsive component, UI critique with edits, search debugging, a refactor and project onboarding.

```sh
LAB="$(mktemp -d)"
python3 -I benchmarks/run.py --template > "$LAB/stock-pairs.csv"
python3 -I benchmarks/run.py --template > "$LAB/upgrade-pairs.csv"
python3 -I benchmarks/lab.py "$LAB/stock"
python3 -I benchmarks/lab.py "$LAB/previous"
python3 -I benchmarks/lab.py "$LAB/candidate"
```

Use three conditions per host and model. Leave stock unchanged. In separate temporary homes install a reviewed 1.2.0 release in previous and 1.3.1 in candidate with identical choices. Keep user rules identical. Separate stock versus candidate and previous versus candidate CSVs, with the comparison label identical within each pair. Both comparisons use candidate as `scopekit`. Record any reused observation once in the raw data. Never pool comparisons. Run hosted trials only with permission.

1. Use fresh directories for every task and replicate. Ensure no parent, personal or cached agent rules leak into the control. Run in isolated client profiles with the same tool permissions. Prefer randomized arm order and multiple pairs.
2. Record the date, client build, loaded instructions and cache state. Hold resolved model version, reasoning setting, user prompt, application files, runtime, tool budget, deadline and access constant. Use the identical application snapshot ID in both rows. Keep installation overhead as a separately reported setup measurement. Include map overhead when measuring cold onboarding.
3. Give only the same task to each agent. Score the acceptance criteria independently, preferably blind to treatment. Run `python3 -m unittest discover -s tests` in each application and task-specific checks. Starter tests alone cannot verify a solution. For UI tasks capture equivalent screenshots and interactions. For a race use a controlled interleaving with timeouts. Count changes to unrelated files excluding the installed adapters.
4. Fill the two rows for each pair in the CSV. Remove entire unused pairs. Use a unique pair ID for each replicate. Copy the same scenario, model, snapshot and conditions into both arms. Enter tests_pass and correct as 0 or 1. Use blank for unknown metrics. Include failed and timed-out runs. Do not silently discard failures.
5. Run `python3 -I benchmarks/run.py --compare "$LAB/stock-pairs.csv"` and repeat with the upgrade file. Use separate inputs per model, host and scenario to avoid aggregating unlike pairs. It rejects unmatched identities and duplicates. The output gives per-arm medians and the median paired difference, guided minus baseline. Binary outcomes use means. Each metric reports only pairs with both values.

Count reads from tool logs using normalized file paths. Repeat reads are reads after the first of the same unchanged content. Count tool invocations including failed calls. Time to locate ends when the responsible file and symbol are first identified. Total time includes verification. Use provider usage data and the actual billing schedule for cached and uncached input, output and additional charges. Avoid counting cached input twice. Record currency and date in conditions. Store aggregate observations locally. Never include raw prompts, credentials or source code in a public report.

The Orderdesk pilot used a different task set. The seven-task protocol has no recorded model comparisons here.
