# ScopeKit 2.1.4 verification

25 December 2026 · tag `v2.1.4`

**Local checks on macOS arm64.** All 112 tests passed on Python 3.13.3 with Chromium enabled. Python 3.10.22 and 3.14.5 each ran them with no failures and two optional browser skips. The consistency check, offline benchmark report, Orderdesk report, Aware report and release archive also passed.

**Upgrade.** In a disposable home, an Aware install for Claude Code, Codex and Cursor moved from 2.1.3 to 2.1.4 with `update --global`. All three files received the new wording and personal text was kept. Rollback restored the 2.1.3 files, and uninstalling restored the original file.

**Hosted CI.** Create the tag only after every job passes on its commit. See the [workflow runs](https://github.com/shashwat2048/scopekit/actions/workflows/ci.yml) for Linux, macOS and Windows results.

**Live sessions.** 27 Claude Code sessions with Haiku 5.5 compared no rule, the 2.1.3 rule and this rule on three tasks from the [Aware benchmark](benchmarks/aware_ab/README.md), nine sessions each. Every session made the requested fix. This rule and 2.1.3 each caught 36 of 36 related failures, and sessions with no rule caught 9 of 36. This rule cost 2.7 times as much as no rule on these tasks, close to 2.1.3. The tasks were already known. The session records are not published.

**Not checked.** The effect on ordinary bugs was sampled in only six sessions per version, so no saving is claimed. The narrower wording could miss failures outside the areas it names. It has not been measured in other clients.

## Historical 2.1.3 verification

25 December 2026 · tag `v2.1.3`

**Local checks on macOS arm64.** Python 3.12.16 and 3.14.5 each ran 112 tests with no failures and two optional browser skips. The consistency check, offline benchmark report and Orderdesk report also passed.

**Upgrade.** In a disposable home, an Aware install for Claude Code, Codex and Cursor moved from 2.1.2 to 2.1.3 with `update --global`. All three files received the corrected second check, and personal text was kept. Uninstalling restored the original file.

**Database behavior.** On PostgreSQL 16.15 at its default isolation level, two simultaneous withdrawals were each tried ten times. Reading and writing in one plain transaction overdrew the account every time. A conditional update and `SELECT ... FOR UPDATE` never did. For a payment reference arriving twice at once, a lock before the read recorded it twice every time, because there was no row to lock. A unique constraint never did. MySQL was not tested.

**Hosted CI.** Create the tag only after every job passes on its commit. See the [workflow runs](https://github.com/shashwat2048/scopekit/actions/workflows/ci.yml) for Linux, macOS and Windows results.

**Live sessions.** 32 Claude Code sessions with Haiku 5.5 compared this rule with the 2.1.2 rule on four tasks from the [Aware benchmark](benchmarks/aware_ab/README.md), 16 sessions each. Every session made the requested fix. The new rule caught 65 of 65 related failures and the old one 62 of 65. That is too few sessions to show an improvement. It shows no sign of harm. Median estimated cost was $0.0193 against $0.0167. The tasks were already known, and their apps use SQLite. The session records are not published.

**Not checked.** The new rule has not been compared with no rule, or measured in other clients or on PostgreSQL projects. The browser tests were not run for this release.

## Historical 2.1.2 verification

24 December 2026 · tag `v2.1.2`

**Local checks on macOS arm64.** Python 3.10.22, 3.13.3 and 3.14.5 each ran 112 tests with no failures and two optional browser skips. The browser tests then passed separately with Chromium on Python 3.14.5. The consistency check, offline benchmark report, Orderdesk report and release archive also passed.

**Live sessions.** The [Aware benchmark](benchmarks/aware_ab/README.md) used the exact rule text in this release for rounds 3 and 4. It also reports the rounds that found no benefit or were inconclusive.

**Hosted CI.** The tag is created only after every job passes on its commit. See the [workflow runs](https://github.com/shashwat2048/scopekit/actions/workflows/ci.yml) for Linux, macOS and Windows results.

**Not checked.** The rule has not been measured in Cursor, Codex or other clients, or on large codebases. The Complete project guide does not include the new checklist.

## Historical 2.1.1 verification

24 December 2026 · tag `v2.1.1`

**Local checks on macOS arm64.** Python 3.10.22, 3.13.3 and 3.14.5 each ran 109 tests with no failures and two optional browser skips. The browser tests then passed separately with Chromium on Python 3.14.5. The consistency check, offline benchmark report, Orderdesk report and release archive also passed.

**Upgrades.** In a disposable home, an Aware install moved from 2.1.0 to 2.1.1 with `update --global`. Personal text above and below the managed section was kept. The steps in the README upgrade prompt were also rehearsed on personal and project installs from 1.3.1 and 2.0.0.

**Hosted CI.** The tag is created only after every job passes on its commit. See the [workflow runs](https://github.com/shashwat2048/scopekit/actions/workflows/ci.yml) for Linux, macOS and Windows results.

**Not checked.** No live client session has tested whether the reworded Aware rule changes what an agent does. Effects on correctness, tokens, time and cost are unmeasured. `doctor` cannot see text pasted into Cursor User Rules.

## Historical 2.1.0 verification

24 December 2026 · revision `216d329` · tag `v2.1.0`

**Hosted CI.** All eight jobs passed in [run 51539024534](https://github.com/shashwat2048/scopekit/actions/runs/51539024534). They cover the offline suite on Linux, macOS and Windows with Python 3.10 and 3.13, the Chromium browser tests on Linux and the release archive.

**Local checks on macOS arm64.** Python 3.10.22, 3.13.3 and 3.14.5 each ran 105 tests, with 103 passes and two optional browser skips. The browser tests then passed separately with Chromium on Python 3.14.5. The consistency check, offline benchmark report and Orderdesk report also reproduced.

**Setup modes.** Aware, Complete and Standalone were exercised in disposable homes and projects, using the commands printed in the README.

- Standalone and Aware left the practice project byte-for-byte unchanged.
- Complete kept existing `AGENTS.md` text. Uninstalling restored the original file.
- A personal 1.3.1 install switched to Aware. Its workflow copies were removed and unrelated Codex instructions were kept.
- The test suite covers Aware previews, repeat updates, refusal on edited content, rollback and removal.

**Not checked.** No live client session tested whether an agent loads or follows the Aware rule, and the README setup prompts were not run by an agent. Token, time and cost effects of 2.x are unmeasured. `doctor` does not warn when a project install overlaps a personal Aware rule.

## Historical 2.0.0 verification

All 102 tests passed on macOS arm64 with Python 3.13.3 and Chromium enabled. Python 3.10.22 and 3.14.5 each passed 100 with two optional browser skips. A disposable mixed project and home stayed byte-for-byte unchanged across navigation, change review, both doctor modes and a specialist lookup. The suite also exercised literal paths, ignored tracked files, links and the optional four-workflow `focused` profile.

All 127 routing cases and the historical Orderdesk report reproduced offline. The handoff checks passed 24 probes, ten guide budgets and 18 protected files. Upgrades from 1.3.1 passed project preview, repeat update, rollback, conflict and uninstall checks in all three native modes. A temporary personal setup also passed removal, restoration with old-version verification and update. Hosted Linux, macOS and browser jobs passed at `fa63cf3`. The Windows jobs failed there on a short-name collision in a test fixture, since corrected. Confirm the next hosted run before relying on Windows. Live client behavior was not checked for 2.0.0.

## Historical 1.3.1 verification

23 December 2026 · GitHub distribution · local macOS arm64 checks

## Release checks

- Python 3.10.22, 3.13.3 and 3.14.5 each ran the offline suite with 93 passes and two optional browser skips. All 95 tests passed on Python 3.14.5 with Playwright and Chromium enabled.
- All 127 authored routing cases reproduced the offline snapshot. The separate handoff checks passed 24 probes, eight guide budgets, the project-only instruction audit and 18 protected files. All 27 workflows and four built-in profiles remain available.
- The full-stack project guide measures 598 UTF-8 bytes, 83 words and 118 o200k_base tokens. Reading the optional index brings it to 1,426 bytes and 313 tokens. The 1.2.0 guide measured 2,264 bytes and 473 tokens. These are [instruction sizes](benchmarks/README.md), separate from client usage.
- The release ZIP was built twice from an isolated Git index. The SHA-256 digests agreed. The extracted files matched the reviewed source and reproduced both offline reports. The paid session runner, personal client settings, raw answers and interim reports are excluded.

## Reproduction

From the trusted toolkit root with Python 3.10+, Git and Node, run the offline checks below. No model credentials are needed.

```sh
python3 -I kit.py --version
python3 -I scripts/check.py
python3 -m unittest discover -s tests -v
python3 -I benchmarks/run.py --check
python3 -I benchmarks/agent_ab/finalize.py --check
```

With Playwright and Chromium available, use `SCOPEKIT_BROWSER_TEST=1 python3 -m unittest discover -s tests -v`. Set `SCOPEKIT_EVIDENCE` to a fresh private directory outside the checkout to retain screenshots and observations.

## Routing and agent results

The [Orderdesk pilot](benchmarks/agent_ab/results/final.md) measured 1.3.0 at `b2d6cfe`. The 278 completed sessions and 30 usage-limit interruptions are recorded separately. The standard project install matched stock on all 77 paired core verdicts. Estimated cost increased on each model. The [measurement tables](benchmarks/agent_ab/results/measurements.md) report differences by task and model. No new model sessions were used to verify 1.3.1.

The 36 separate routing prompts matched 15/36 complete expectations on the original revision. After reviewing those prompts, 1.3.1 matched 36/36 workflow expectations, all six explicit high-risk labels and 32/36 complete expectations. Four symptoms or requests for diagnosis retain read-only handling. The second result is a regression check on known prompts. Additional tests cover access questions containing several verbs and changes that combine a schema edit with UI work.

## Installation and recovery

Isolated homes and temporary Git projects exercised upgrades from both 1.2.0 and 1.3.0. Each project migration used a custom subset for Cursor, Claude and Codex with native discovery off, in `.agents` and in `.claude`. Checks covered dry runs, saved selections, repeated updates, preservation of surrounding edits, refusal on conflict, rollback with old-version verification and uninstall.

Five personal configurations per starting version covered minimal, backend, frontend, fullstack and custom selections. The application directory remained untouched. Tests verified previews, repeatability, one-step recovery and preservation of local text. See [ownership and recovery](docs/USAGE.md#ownership-and-recovery) for the rollback procedure.

## Rendered regression

The synthetic Fold print fair keeps its original HTML, rejected mock and delivered version separate. A prompt requesting Playwright CLI dialog verification selects the read-only ui-review guide. The test uses the existing Python runner with synthetic in-memory pages and intercepted requests. The standalone Playwright CLI was not required.

| Page and state | CSS viewport | Broken mock | Repair and observed check |
| --- | --- | --- | --- |
| Safety, route inventory | Static and all rendered sizes | Missing safety.html | Restore the page. Static parity reports four matching pages and the browser finds the heading |
| Home, primary action | 320×700, 390×844, 768×1024, 1024×585, 1440×900 | Join now led to Support | Restore Explore creators and creators.html. Parity detects text and link drift. Clicking reaches Creators |
| Home, Creators and Support, initial layout | 320 and 390 wide | 159 and 93 pixels of overflow | Remove the forced minimum width. The audit probe reports zero overflow across all delivered pages |
| Support, keyboard dialog | All five sizes | Escape was canceled and focus stayed inside | Allow native dismissal. Tab and Enter open the dialog, Escape closes it and focus returns to the trigger |
| Support, denial and retry | All five sizes | Retained input after denial | Keep the alert and entered value. A second simulated submission reports success |
| Home, motion | 1024×585 | Same sampling window on both builds | Chromium 161 on macOS arm64 sampled 108 callback intervals in a 1.8 s delivery run, with zero above 41.67 ms. Reduced-motion checks found no active animations |

The callback sample is a proxy for timing during one rotation. It cannot establish presented frames, smoothness on other hardware or universal frame rate. Evidence covers this fixture only. No remote design file was created or inspected.

## Remaining verification

Fresh client discovery, remote Figma delivery and production systems remain unverified. The synthetic service and browser fixtures do not establish correctness in an application. See [client acceptance](docs/COMPATIBILITY.md#five-minute-client-acceptance-test).
