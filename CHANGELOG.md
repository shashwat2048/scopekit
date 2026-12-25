# Changelog

## 2.1.4 · a narrower rule

- Narrow the Aware rule to lower its cost on ordinary bugs. The checks now apply to money, stock, balances, limited capacity and the status of an order, booking or payment. "Other shared state" is gone, because agents read it as almost any database code.
- Ask agents to leave unrelated features alone, and to test only the checks that could happen in the code at hand. The four checks are otherwise unchanged.

In a small check on three known tasks with Haiku 5.5, nine sessions each, this wording and 2.1.3 both caught 36 of 36 related failures. Sessions with no rule caught 9 of 36. On those tasks it cost about the same as 2.1.3. Ordinary bugs were checked in only six sessions per version, so no saving is claimed. The session records are not published. Refresh a personal Aware install with `update --global`, then replace any copy pasted into Cursor.

## 2.1.3 · safer advice for simultaneous writes

- Correct the second check in the Aware rule. It said that reading and writing inside one transaction is enough. At the default isolation levels of PostgreSQL and MySQL, two transactions can still read the same value and overwrite each other. The rule now asks for a conditional update with its affected row count checked, a unique constraint, or a lock taken before the read.
- State in the README that only Aware includes the four checks, and link to the website.

The published benchmark measured the 2.1.2 wording. In a small check of 32 sessions, the new wording did no worse than the old one, 65 of 65 related failures against 62 of 65. See [verification](VERIFICATION.md). Refresh a personal Aware install with `update --global`, then replace any copy pasted into Cursor.

## 2.1.2 · checks in the rule

- Put four checks directly in the Aware rule for changes to money, stock, balances, limited capacity or other shared state. Agents no longer need to run a command to see them, and other changes skip them.
- Ask agents to report these risks without editing during reviews and questions.
- Publish the Aware benchmark with its tasks, hidden checks, session records and scoring script. It includes the rounds that showed no benefit or were inconclusive.

In small test apps the checklist helped Claude Code catch far more related failures on hard tasks. Those sessions cost about 30 to 130 percent more. Refresh a personal Aware install with `update --global`, then replace any copy pasted into Cursor.

## 2.1.1 · reachable failure checks

- Print companion notes with `skills NAME --ref NOTE`. `skills NAME` now lists its notes and their folder, so relative links work from any project.
- Lead the Aware rule with payment, inventory, retry and concurrency checks. It now tells agents to prefer a project's own tools and same-named skills.
- Make `doctor` report a project install that overlaps a personal Aware rule, and Cursor rule files that differ from the current Aware rule.
- Add a single README prompt for upgrading an existing setup.

Refresh a personal Aware install with `update --global`, then replace any copy pasted into Cursor. The effect of these changes on agent results is unmeasured.

## 2.1.0 · personal awareness

- Add an optional personal rule with command examples and task cues. It uses the trusted checkout directly, without installing workflows or generating a map.
- Keep standalone use and existing profiles available. Switching to awareness removes only previously managed bundle content, subject to ownership checks.

## 2.0.0 · on-demand repository tools

- Use navigation and verification directly from a trusted checkout. No setup, persistent rules or routing step is required.
- Narrow Git inventory for scoped maps, searches and changes, and for single-file outlines. Preserve literal path names and ignore filters.
- List or explicitly install the four-workflow `focused` profile. Existing profiles, installation defaults, ownership checks and recovery commands remain compatible.
- Keep the Git index untouched when `changes` meets files with stale timestamps.
- Accept Windows short paths such as `RUNNER~1` in `doctor --instructions`. Symlinked and junction roots are still refused.
- Name the correct base when a scoped `changes` covers only new files, and warn when `--in-dir` names a missing folder.
- Preserve the 1.3.0 agent study as historical evidence. No live performance claims are made for 2.0.0.

## 1.3.1 · routing and benchmark verification

- Keep simple version bumps and single-file variable renames lightweight. Preserve the distinction between advice, investigation and requested changes.
- Recognise access-check questions, account deletion, discount codes and database column changes. Improve diagnosis, maintenance, performance, planning and motion suggestions.
- Include the [Orderdesk pilot](benchmarks/agent_ab/results/final.md), sanitized measurements, grading fixtures and an offline report check. The earlier sessions showed the same core outcomes on 77 matched stock and standard-install pairs.
- Keep private experiment data, paid session tooling and local application settings out of release archives. The 27 workflows, guide, profile choices and installer format are unchanged.

## 1.3.0 · optional workflows and instruction checks

- Made specialist selection optional in every adapter. The guide is 83 words and the on-demand index lists installed workflows only. All 27 names, profiles and native options remain available.
- Separated lookups from test writing, preserved read-only screenshot comparisons and expanded wallet, retry and competing-writer checks. Direct tasks skip map and UI discovery.
- Recognized requests to show tests, list files, map a repository or leave code untouched. Movie credits no longer trigger financial checks on their own. A separate wallet or billing signal still does.
- Added a bounded, project-only `doctor --instructions` report with optional JSON. The command suggests manual checks and makes no edits.
- Updated onboarding, domain notes, migration guidance and the offline report. CI checks the saved measurements against rendered files and 127 authored routing examples.

## 1.2.0 · frontend design and verification

- Added five focused references to the existing 27 workflows. Named requests now select composition, reference selection, screenshot implementation or a read-only UI audit.
- Scoped DESIGN.md discovery to UI work. Keep the original copy, links, assets and route inventory during redesigns.
- Protected service checks in mixed payment defects and bounded explicit selection to three workflows.
- Added a four-page browser regression, 23 routing cases, personal guide budgets and selected context measurements including guides. The original profile sets and core instructions are unchanged.

## 1.1.0 · frontend redesign and verification

- Added ordered multi-workflow selection, page coverage and fixed-copy checks, plus an editable Figma delivery guide.
- Expanded the visual catalog to 24 references. Added targeted Astryx, shadcn/ui and Hairline guides with package-aware suggestions.
- Added static HTML comparison, optional short-viewport hero checks, installed version reporting and 40 frontend routing examples.
- Corrected false matches involving onboarding, shipping, profile screens, error states, named libraries and UI polish. Kept the 27 workflows and existing profiles.

## 1.0.0 · initial distribution

- Added project and personal installation with preflight checks, ownership receipts, previews, updates, removal and one-step undo.
- Added a compact guide, 27 workflows and risk-aware local recommendations across eight modes.
- Added private Git maps, symbol and test discovery, optional client pickers and six client adapter targets.
- Added frontend design references, motion examples, static metadata checks and optional local browser checks.
- Added the local practice app, routing fixtures, paired-run evaluation and release checks.

See [verification](VERIFICATION.md) for tested scope and remaining limitations.
