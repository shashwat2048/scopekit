# ScopeKit 1.1.0 verification

**22 December 2026 · Local release candidate · No public release made**

The Linux file operations and offline checks passed. A later macOS run on this checkout also passed the offline suite, routing fixtures, disposable walkthrough, failed-update refusal and rollback. The optional real-browser check remains open. The archive contains 123 files, including the implementation, workflows, documentation, licenses and CI configuration. There is no application checkout, Git history, personal agent configuration or dependency installation in the ZIP.

## What ran

| Check | Observed result |
| --- | --- |
| Environment | Original run: Linux, Python 3.12.16, Git 2.56.1 and Node.js 24.24.0. Follow-up: macOS, Python 3.14.5 and Git 2.54.0 |
| Offline suite | 52 tests discovered. 51 passed. One optional live Chromium fixture skipped in the offline run |
| Routing fixtures | 48 of 48 authored cases matched mode, primary choice, risk and read-only expectation. Additional checks cover path hints, manual selection and profile limits |
| Frontend routing | On 40 additional authored prompts, 1.0.0 matched the first workflow and read-only flag in 15 cases. 1.1.0 matched all 40, plus the requested guide sets. Both CLIs ran with the fullstack profile. These examples were used during development |
| Upgrade from 1.0.0 | Tested project and personal installs with Cursor, Claude Code, Codex and native wrappers in disposable directories. Preview kept the old skill intact. Update, verify, rollback, old-version verify and uninstall restored the original bytes |
| Installer | Fresh project, interactive input, repeated setup, global scope, six adapter targets, selective profiles, optional native wrappers and paths with spaces exercised in temporary homes |
| Preservation and recovery | Existing instructions restored byte for byte in the walkthrough. Edits outside markers survived. Managed edits, collisions, legacy rules, overridden instructions and invalid receipts were exercised. Simulated write failure restored the original. Rollback after an update and after uninstall passed |
| Repository intelligence | Backend, frontend and mixed fixtures, manifests, Git changes, symbol ranges, imports, test candidates, ignored tracked files, links, stale caches, malformed manifests and missing Git covered |
| Frontend | Static metadata and URL handling, simulated DOM and frame sampling, motion fallback, reduced motion, disposal and sprite drawing exercised. No live viewport or accessibility certification |
| Redesign | Combined workflow order, Figma and content requirements, package detection in two workspaces, duplicate pickers, changed page lists, altered text, labels, links, form actions and empty app shells exercised. Checked the hero warning logic using simulated coordinates |
| Package references | Reviewed the 24 reference projects and added targeted integration guidance for Astryx, shadcn/ui and Hairline. No dependency installation or live compatibility run against those packages |
| Packaging | Local link and section checks, profile budgets, YAML parsing, skill metadata, original notices, Git whitespace checks, ZIP integrity and targeted scans for private identifiers, unsafe archive paths and credential patterns passed |
| Fresh extraction | In a temporary home, installed and repeated the project setup, inspected map and symbols, tested the sample app, changed profiles, rolled back, uninstalled and tried global setup. Updated a dummy GitHub URL in a disposable copy, initialized Git, staged the release file list, rebuilt the ZIP and reran tests |

## Context measurements

The rendered fullstack project guide measured 2,264 UTF-8 bytes, 2,246 characters and 320 words. All 27 workflow files together measured 56,119 bytes before companion references. The practice map measured 672 bytes. These measurements cover text payloads only. See the [offline data](benchmarks/offline.json) and [matched trial protocol](benchmarks/README.md).

## What changed for frontend work

- A multi-stage request could previously collapse to a single skill. The combined example now selects designer, ss-frontend and ui-review, with instructions for page coverage, editable frames and motion evidence. Client-specific slash syntax still depends on the client.
- Named UI tools used to fall through to general advice. Local manifest clues and explicit library names can now select a relevant guide. A thin border stays a CSS task.
- An onboarding screen, shipping label or profile could select unrelated engineering workflows. These examples now distinguish the UI intent.
- An unchanged-copy request now has an optional HTML comparison, with explicit limitations. The viewport check flags potential layout issues for inspection. Neither proves visual quality.
- The compact full-stack guide grew by 122 bytes and 19 words. New guides are separate. No measured savings in model cost are available.

## Earlier fixes kept under test

- Separated reviewing a bug fix from authorizing edits. Distinguished a session handoff from authentication. Escalated duplicate payments and competing writers.
- Routed a new animated landing page through product design before motion. Restricted partial profile hints and removed unavailable cross-links from selected installs.
- Moved cached-map conflict detection ahead of instruction writes. Added post-write verification, recovery tests and overlap warnings.
- Recognized the practice project's plain HTML entry point and in-process Python API without requiring a specific framework.

## Remaining verification

- The optional browser test was not run on this Mac. Playwright is not installed here. Run the [browser fixture](FRONTEND.md#check-a-page) on a configured machine or in CI.
- Actual agent discovery, automatic compliance, native pickers and editor-specific precedence remain untested in a fresh client session. Check the [client matrix](docs/COMPATIBILITY.md).
- Windows, hosted GitHub Actions, external link availability across regions, live database workloads and production deployments were not tested. The archive scan is a targeted check and cannot prove the absence of every sensitive string.
- No live model A/B sessions, provider token counts, cost comparisons or productivity gains were measured. The optional tokenizer was unavailable. The eight pstack workflows came from the earlier curated distribution. The distribution includes its MIT notice. The full historical upstream tree was unavailable for independent comparison.

## Reproduce

From the toolkit root run the commands below. The release packaging step additionally requires a reviewed Git index.

```sh
python3 -I scripts/check.py
python3 -m unittest discover -s tests -v
python3 -I benchmarks/run.py
```
