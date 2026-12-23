# ScopeKit 1.2.0 verification

23 December 2026 · Local candidate based on `73800caf748430856214ebcf03d9a69898816521`

## Scope and reproduction

The baseline contained 53 tests. The offline run passed 52 and skipped the browser fixture, which also passed separately. The candidate adds routing, selective installation, package discovery, static comparison and browser tests. Run the first three commands from a trusted source root. The last two use an environment with Python Playwright and Chromium already installed.

```sh
python3 -I scripts/check.py
python3 -m unittest discover -s tests -v
python3 -I benchmarks/run.py
SCOPEKIT_BROWSER_TEST=1 python3 tests/test_frontend.py Frontend.test_browser -v
SCOPEKIT_BROWSER_TEST=1 python3 tests/test_flow.py -v
```

Local target environments were macOS arm64, Python 3.13.3 and 3.14.5, Git 2.54.0 and Node 22.12.0. The offline suite has 63 tests including two opt-in browser checks. For an integrated run use `SCOPEKIT_BROWSER_TEST=1 python3 -m unittest discover -s tests -v` with the browser environment. Set `SCOPEKIT_EVIDENCE` to a fresh private directory outside the checkout to retain the fair fixture screenshots and observation files.

## Contracts and measurements

- The pre-edit capture matched the reference byte for byte. All 638 comparisons held, including 51 routes and 12 adapter configurations. The comparison normalizes the bundle version and excludes notice changes. The receipt now reports 1.2.0 and upstream notices are unchanged.
- All 48 original routes, 40 frontend cases and 23 new cases matched. The [payload report](benchmarks/README.md) includes actual local token counts, guide bytes, words and the extra cost of focused reading. These authored cases measure deterministic routing only.
- Disposable Git roots and temporary homes exercised project and personal upgrades from 1.1.0 with Cursor, Codex and Claude Code. The four built-in profiles and two single-workflow profiles covered native modes off, agents and claude across twelve configurations. Preview left original bytes intact. Update, verify, doctor, map, repeat update, rollback, old-version verification and removal preserved profile and agents. Fresh installs refused changes to edited managed blocks and retained surrounding user edits.
- The combined redesign brief kept designer → ss-frontend → ui-review, editable Figma coverage and copy preservation. Review-only instructions suppressed write guidance. No remote Figma file was created or inspected.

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

The callback sample is a proxy for timing during one rotation. It cannot establish presented frames, smoothness on other hardware or universal frame rate. Evidence covers this fixture only. The sequential checkout example and routing cases establish no database concurrency guarantees.

## Remaining verification

Python 3.10 was unavailable locally. Hosted CI, Linux and Windows for this candidate, client discovery in fresh IDE sessions, real Figma delivery, live databases and production systems remain unverified. No live model comparison, provider usage or cost measurement was performed. See [client acceptance](docs/COMPATIBILITY.md#five-minute-client-acceptance-test).
