# ScopeKit 1.3.0 verification

## Routing review

The follow-up to `cae12cbe2515789cc18bd4a7be8e2b7a92650186` corrects four reproduced misses. Showing billing tests and mapping a repository are read-only lookups. A request to leave code untouched keeps a dialog fix read-only. A typo in movie credits takes the quick path. The added tests also cover explicit edits after a lookup, a copy-only restriction during a redesign, financial file hints and a profile without repo-map.

On macOS arm64 with Python 3.14.5, 81 tests passed offline with two browser skips. All **83 tests** passed with Chromium enabled. The 127 authored examples reproduced the saved report exactly. All 24 handoff probes, eight guide budgets, 18 preservation checks, the instruction audit fixture and the three 1.2.0 project migration modes passed. The router remains a wording-based hint. These results cover the local revision and do not measure live client behavior.

## Original candidate

23 December 2026 · Local candidate based on GitHub revision `d5eb54570a28f8c958ed427ea26f2339313e5d82`

## Scope and reproduction

The 1.2.0 baseline matched the saved report and passed 61 tests with two optional browser skips. The candidate passed 78 tests with the same two skips on macOS arm64 using Python 3.10.22, 3.13.3 and 3.14.5. A Python 3.14.5 run with Playwright 1.66.1 and Chromium 161.0.8219.4 passed all **80 tests**. The local tools included Git 2.54.0 and Node 26.7.0.

Run these from the trusted source root. The last two checks require the optional browser environment. Set `SCOPEKIT_EVIDENCE` to a fresh private directory outside the checkout to retain the fair fixture screenshots and observations.

```sh
python3 -I scripts/check.py
python3 -m unittest discover -s tests -v
python3 -I benchmarks/run.py --check
SCOPEKIT_BROWSER_TEST=1 python3 tests/test_frontend.py Frontend.test_browser -v
SCOPEKIT_BROWSER_TEST=1 python3 tests/test_flow.py -v
```

## Contracts and measurements

- The original 48 general, 40 frontend and 23 resource cases still match. All 16 [additional cases](benchmarks/adaptive.json) match. A separate development set improved from 15/24 to 24/24 and all eight project and personal guide budgets passed. These examples are known to the implementation.
- All profiles use the same 83-word guide. The full-stack project guide went from 2,264 to 598 bytes and from 473 to 118 local o200k_base tokens. Including the new optional index brings the total to 1,426 bytes and 313 tokens. The [offline report](benchmarks/README.md) distinguishes installed files, adapter markers, selected workflows and references.
- The previous core test required all workflow names in every full guide. Its replacement checks the exact installed index, resolved skill bodies, invocation, prefixes, placeholders and budgets across built-in and custom selections. The conflict fixture now edits inside the managed marker pair without depending on a removed phrase.
- All 27 workflows, the 18 protected files including the backend, contract, eight pstack license copies and prior routing fixtures, and the seven matched scenarios were preserved. Payment routes retain operation identity, all writers, replay, concurrency and recovery checks. In the deliberately faulty practice app, a two-party barrier reproduced two successful reservations against one unit with zero remaining. The fixture remains an exercise. Neither these checks nor a route establish production transaction safety.
- The explicit instruction audit passed the external smoke fixture and local tests for cross-file duplication, overrides, unconditional checks, stale eager loading, project isolation, ignored tracked and untracked rules, invalid data, limits, links and stable output. A clean all-client installation yielded no findings. The audit excludes exact current managed blocks and reports hypotheses for human review.

## Installation and recovery

The matrix rendered individual and mixed clients in project and personal scopes with native wrappers off, in `.agents` and in `.claude`. Isolated Git roots and homes exercised a 1.2.0 custom project installation with Cursor, Claude and Codex in all three native modes. Preview, repeated update and rollback preview left snapshots unchanged. Upgrade retained the selection and surrounding team bytes. Rollback restored the previous files and passed verification with the original CLI. An edited managed file stopped update without writes. Uninstall preserved user text.

Separate temporary homes covered minimal, backend, frontend, fullstack and custom upgrades with Claude alone, mixed clients and all clients. The personal tests checked saved choices, repeatability, one-step undo, old-version verification, removal and an untouched application directory. A manual Cursor User Rule still needs replacement by its owner.

Packaging used a separate temporary index of reviewed files. Two builds produced identical SHA-256 values. All 135 extracted members matched the candidate. Version, consistency, saved report and five representative CLI routes were checked outside the source checkout.

## Rendered regression

The synthetic Fold print fair keeps its original HTML, rejected mock and delivered version separate. A prompt requesting Playwright CLI dialog verification selects the read-only ui-review guide. The test uses the existing Python runner with synthetic in-memory pages and intercepted requests. The standalone Playwright CLI was not required.

| Page and state | CSS viewport | Broken mock | Repair and observed check |
| --- | --- | --- | --- |
| Safety, route inventory | Static and all rendered sizes | Missing safety.html | Restore the page. Static parity reports four matching pages and the browser finds the heading |
| Home, primary action | 320×700, 390×844, 768×1024, 1024×585, 1440×900 | Join now led to Support | Restore Explore creators and creators.html. Parity detects text and link drift. Clicking reaches Creators |
| Home, Creators and Support, initial layout | 320 and 390 wide | 159 and 93 pixels of overflow | Remove the forced minimum width. The audit probe reports zero overflow across all delivered pages |
| Support, keyboard dialog | All five sizes | Escape was canceled and focus stayed inside | Allow native dismissal. Tab and Enter open the dialog, Escape closes it and focus returns to the trigger |
| Support, denial and retry | All five sizes | Retained input after denial | Keep the alert and entered value. A second simulated submission reports success |
| Home, motion | 1024×585 | Same sampling window on both builds | Chromium 161 on macOS arm64 sampled 109 callback intervals in a 1.8 s delivery run, with zero above 41.67 ms. Reduced-motion checks found no active animations |

The callback sample is a proxy for timing during one rotation. It cannot establish presented frames, smoothness on other hardware or universal frame rate. Evidence covers this fixture only. No remote design file was created or inspected.

## Remaining verification

Hosted CI, Linux and Windows for this candidate, discovery in fresh client sessions, remote Figma delivery, live databases and production systems remain unverified. No live model comparison, provider usage or cost measurement was performed. See [client acceptance](docs/COMPATIBILITY.md#five-minute-client-acceptance-test).
