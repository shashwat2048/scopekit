# ScopeKit

<p align="center">
  <img src="ScopeKit-Kitten.png" width="480" alt="ScopeKit wordmark with a cartoon kitten looking through a purple telescope, captioned 27 workflows for AI coding agents">
</p>

ScopeKit helps your coding agent navigate a repository, find the relevant code, trace dependencies and verify its changes. It is a local command-line tool with 27 optional workflows. It needs only Git and Python, and makes no model calls.

**Website:** [getscopekit.vercel.app](https://getscopekit.vercel.app), with a playable bug hunt, the benchmarks and the story behind it.

## Quick start

**Open your project in your coding agent, choose a mode below and paste the corresponding prompt. If unsure, choose Aware.**

| Mode | Best for | What it adds |
| --- | --- | --- |
| 🧭 [Aware](#aware-recommended) | Everyday work across all your projects | One short personal rule per client, with the four checks |
| 📦 [Complete](#complete) | One project, or a team sharing a repo | Project instructions and all 27 workflows, without the four checks |
| ⚡ [Standalone](#standalone) | Trying it once | Nothing beyond the ScopeKit checkout |

You need Git, Python 3.10+ and an agent that can run terminal commands. These instructions cover 2.1.4. Already using ScopeKit? [Upgrade with one prompt](#upgrade-to-the-latest-version).

### Aware (recommended)

Your agent gets one [short rule](core/awareness.md) with four checks to make before finishing a change to money, stock, balances, limited capacity, or the status of an order, booking or payment. Other changes skip them. It also says where the ScopeKit commands are, and your agent decides when to use them.

```text
Set up ScopeKit Aware for me across projects. Do not change this project.

1. Check for Git and Python 3.10+. Stop if either is missing.
2. Clone https://github.com/shashwat2048/scopekit to ~/scopekit.
   If it exists, confirm its origin is that repository and reuse it.
   If it is older than 2.1.4 with no local changes on main, run
   git pull --ff-only. Never overwrite local work.
3. Read kit.py and engine/install.py there before running them. Below,
   KIT means: python3 -I ~/scopekit/kit.py
   On Windows: py -3 -I "$HOME\scopekit\kit.py"
   Run KIT --version. Stop if it is below 2.1.4.
4. Run KIT doctor --global to detect my clients and any existing install.
   Check this project's AGENTS.md, .claude/rules and .scopekit for
   ScopeKit content too. Report any overlap and leave it in place.
5. Preview, with CLIENTS set to the ones I use from
   codex,claude,cursor,copilot,gemini,windsurf:
   KIT install --global --profile aware --agents CLIENTS --native off --no-map --dry-run
   If doctor showed a personal receipt, preview this instead:
   KIT update --global --profile aware --native off --no-map --dry-run
6. Stop on any conflict. If the preview removes files, show me first.
   Otherwise run the same command without --dry-run, then
   KIT verify --global. Keep all my other instructions unchanged.
7. For Cursor, show me ~/.scopekit/CURSOR.md to paste into User Rules,
   replacing only older ScopeKit text.
8. Tell me to open a new chat and ask: "Which local tool can help you
   trace a feature, and when would you skip it?"
```

Keep `~/scopekit` in place afterwards, because the rule points to it.

### Complete

Your project gets its own instructions and a copy of all 27 workflows, using the `fullstack` profile. You can review everything as a normal Git diff before sharing it.

Complete does not include the four checks from the Aware rule. Its instructions only ask your agent to check a failure path when money, retries, schemas or access change. The 2.1.2 results under [Evidence](#evidence-and-transparency) come from the four checks, so choose Aware if those are what you want.

```text
Set up ScopeKit Complete in this Git project only.

1. Check for Git and Python 3.10+. Stop if either is missing.
2. Clone https://github.com/shashwat2048/scopekit.git to ~/scopekit,
   outside this project. If it exists, confirm its origin is that
   repository and reuse it. If it is older than 2.1.4 with no local
   changes on main, run git pull --ff-only. Never overwrite local work.
3. Read kit.py and engine/install.py there before running them. Below,
   KIT means: python3 -I ~/scopekit/kit.py
   On Windows: py -3 -I "$HOME\scopekit\kit.py"
   Run KIT --version. Stop if it is below 2.1.4.
4. From the project root run KIT doctor and KIT doctor --global. If either
   shows a receipt or bundle, or .scopekit exists here, stop and explain
   my options. Do not change that install.
5. Preview, with CLIENTS set to the ones I use from
   codex,claude,cursor,copilot,gemini,windsurf:
   KIT install --profile fullstack --agents CLIENTS --native off --no-map --dry-run
6. Stop on any conflict. Otherwise run the same command without
   --dry-run, then KIT verify. Keep my existing rules and local changes.
7. Run KIT map --limit 5. Show me one real entry point, a related test if
   there is one, and the files this setup changed.

Do not edit application code or global settings, commit or push.
```

**What it creates:** a `.scopekit/` folder, plus a marked section in the file each client reads, such as `AGENTS.md` or `.claude/rules/scopekit.md`. Text outside the markers stays as it was. Undo records are kept privately in `~/.scopekit-state`.

### Standalone

Use ScopeKit directly from its own folder, with no persistent instructions. This prompt gives you a first look at your project and changes nothing in it.

```text
Try ScopeKit on this Git project without installing it.

1. Check for Git and Python 3.10+. Stop if either is missing.
2. Clone https://github.com/shashwat2048/scopekit to ~/scopekit,
   outside this project. If it exists, confirm its origin is that
   repository and reuse it without changing it.
3. Read kit.py there before running it. Below,
   KIT means: python3 -I ~/scopekit/kit.py
   On Windows: py -3 -I "$HOME\scopekit\kit.py"
   Run KIT --version.
4. From the project root run KIT map --limit 5. Pick a real source file
   from the result and run KIT tests FILE --limit 3.
5. Open the best match. Tell me what the file does, what one assertion
   actually proves, and what looks untested. If no test exists, say so.

Do not install rules, save a map, edit files or change agent settings.
```

## What can I do after setup?

Ask in plain language. There are no commands to memorize.

- **Learn a new repository.** “I'm new here. Where does a request enter this app, and which test should I read first?”
- **Investigate a payment bug.** “Some customers are charged twice when a webhook is retried. Find the cause and show me a failing test before you fix it.”
- **Trace a feature end to end.** “Follow the checkout button from the click to the database. Don't edit anything.”
- **Review a redesign.** “Compare the new homepage with the old one on phone and desktop. Did we lose any content, links or keyboard access?”
- **Check your changes.** “Review my uncommitted changes. What could break, and what isn't tested?”

In Standalone mode, add “use ScopeKit from `~/scopekit`” to your request.

## Available capabilities

| Area | How it helps |
| --- | --- |
| **Repository intelligence** | Maps a project, finds symbols, follows imports and suggests related tests |
| **[Backend engineering](docs/BACKEND.md)** | Checks transactions, retries, concurrency, access and recovery |
| **[Frontend design and verification](FRONTEND.md)** | Guides layout and motion, then checks the rendered page |
| **Full-stack development** | Keeps the UI, API and stored data in agreement |
| **Debugging and quality assurance** | Reproduces failures, reviews diffs and finds test gaps |

<details>
<summary><strong>Browse all 27 workflows</strong></summary>

**Repository intelligence**

- [repo-map](skills/repo-map/SKILL.md): get oriented in a new project
- [how](skills/how/SKILL.md): trace behavior or ownership
- [why](skills/why/SKILL.md): investigate past decisions
- [teach](skills/teach/SKILL.md): explain a subsystem to a learner

**Backend engineering**

- [backend-systems](skills/backend-systems/SKILL.md): change services, data or workers
- [performance](skills/performance/SKILL.md): improve measured latency, throughput or memory
- [security-review](skills/security-review/SKILL.md): check trust boundaries defensively

**Frontend design and verification**

- [ss-frontend](skills/ss-frontend/SKILL.md): design, build or redesign web UI
- [designer](skills/designer/SKILL.md): choose a site's identity and layout
- [animator](skills/animator/SKILL.md): design motion or scroll scenes
- [design-library](skills/design-library/SKILL.md): compare UI systems and visual resources
- [visualize](skills/visualize/SKILL.md): explain data or a mechanism visually
- [sprite-stacking](skills/sprite-stacking/SKILL.md): build a layered sprite turntable
- [ui-review](skills/ui-review/SKILL.md): critique rendered UI

**Full-stack development**

- [ss-fullstack](skills/ss-fullstack/SKILL.md): change a contract across UI and server
- [architect](skills/architect/SKILL.md): compare system designs
- [plan](skills/plan/SKILL.md): break down a complex task
- [sharpen](skills/sharpen/SKILL.md): rewrite a request as a clear brief
- [delivery](skills/delivery/SKILL.md): assess a PR, release or migration

**Debugging and quality assurance**

- [diagnose](skills/diagnose/SKILL.md): isolate a failure or flaky result
- [tdd](skills/tdd/SKILL.md): reproduce a defect with a test
- [verification](skills/verification/SKILL.md): plan tests and regression coverage
- [ss-review](skills/ss-review/SKILL.md): review changes and edge cases
- [interrogate](skills/interrogate/SKILL.md): challenge a design or diff
- [maintenance](skills/maintenance/SKILL.md): refactor code or change dependencies

**Writing**

- [docs](skills/docs/SKILL.md): write technical docs or a handoff
- [unslop](skills/unslop/SKILL.md): edit prose for clarity

</details>

<details>
<summary><strong>Prefer the terminal?</strong></summary>

Run these from your project root, replacing the example names with your own. On Windows, see [Operating ScopeKit](docs/USAGE.md#choose-a-scope).

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" map --limit 5
python3 -I "$SK" find reserve --limit 5
python3 -I "$SK" outline catalog/stock.py
python3 -I "$SK" deps catalog/api.py
python3 -I "$SK" tests catalog/stock.py
python3 -I "$SK" changes --limit 8
python3 -I "$SK" skills backend-systems --ref risk
```

Suggested tests are matched by path, so read the assertions before relying on them.

</details>

## Upgrade, switch modes and uninstall

### Upgrade to the latest version

Open a project that uses ScopeKit, or any project if you only have a personal setup, and paste this. It keeps the mode and clients you already chose.

```text
Upgrade my existing ScopeKit setup to the latest version.

1. Find my ScopeKit checkout, usually ~/scopekit. Confirm its origin is
   https://github.com/shashwat2048/scopekit. If there is no checkout,
   clone that repository to ~/scopekit. If something else is there, stop.
2. Below, KIT means: python3 -I ~/scopekit/kit.py
   On Windows: py -3 -I "$HOME\scopekit\kit.py"
   Use the real path if my checkout is elsewhere. Note KIT --version.
3. If the checkout is on main with no local changes, run
   git pull --ff-only there. Otherwise stop and keep my work. Show the
   new version and summarize what CHANGELOG.md says changed.
4. Run KIT doctor --global, then KIT doctor from this project's root.
   Upgrade only a scope that shows a receipt. If neither does, the
   checkout was all I had to upgrade. If a bundle has no receipt, my
   team may own it, so leave it and tell me.
5. Preview each scope that has a receipt:
   Personal: KIT update --global --no-map --dry-run
   Project: KIT update --no-map --dry-run
6. Stop on any conflict. If a preview removes files, show me first.
   Otherwise run the same command without --dry-run, then
   KIT verify --global or KIT verify to match.
7. If I use Cursor with a personal install, show me ~/.scopekit/CURSOR.md
   to replace the older ScopeKit text in User Rules. Then rerun
   KIT doctor --global and tell me about any Cursor rule it flags.
8. Report the old and new versions and what changed. Remind me to open
   a new chat.

Do not switch modes, change my other rules, commit or push.
```

Run it again in each project that has its own Complete install.

### Switch modes or uninstall

Use one mode per client, so your agent doesn't load the same guidance twice. Update your `~/scopekit` checkout first, then set `SK="$HOME/scopekit/kit.py"`. Every command below is a preview. Repeat it without `--dry-run` to apply it.

| Goal | Preview command, after `python3 -I "$SK"` |
| --- | --- |
| Update a project install | `update --no-map --dry-run` |
| Update a personal install | `update --global --no-map --dry-run` |
| Switch a personal install to Aware | `update --global --profile aware --native off --no-map --dry-run` |
| Remove a project install | `uninstall --dry-run` |
| Remove a personal install | `uninstall --global --dry-run` |

**Moving from a project install to Aware?** Remove the project install first, from that project's root, then use the [Aware prompt](#aware-recommended). If your team shares those files, agree on it with them before removing anything.

In Cursor, also replace or delete the ScopeKit text you pasted into User Rules. See [ownership and recovery](docs/USAGE.md#ownership-and-recovery) for conflicts and rollback, or the [setup prompts](prompts/SETUP.md) for other setups and troubleshooting.

## Compatibility

ScopeKit needs Git and Python 3.10+. It is tested locally on macOS, with CI jobs for macOS, Linux and Windows. Check the [verification report](VERIFICATION.md) before relying on Windows.

| Client | Aware | Complete |
| --- | --- | --- |
| Claude Code, Codex, Copilot CLI, Gemini CLI | Automatic | Automatic |
| Cursor | Paste one rule into User Rules | Automatic |
| Windsurf | Automatic, experimental | Automatic, experimental |
| Other clients | Import one file by hand | Automatic if the client reads `AGENTS.md` |

“Automatic” means ScopeKit writes the file that client is documented to read. Each client decides whether to load it, so confirm in a new chat. See [client support](docs/COMPATIBILITY.md) for what has been tested.

## Evidence and transparency

**The 2.1.2 Aware checklist helped agents catch failures the bug report didn't mention, on hard tasks in small test apps. It does not save tokens, time or money.**

| Claude Code with Haiku 5.5 | Without ScopeKit | With the checklist |
| --- | ---: | ---: |
| Class-booking app, 12 sessions each | 31% | 100% |
| Points transfer, 7 sessions each | 0% | 97% |
| Coupons and withdrawals, 10 sessions each | 88% | 100%, too close to call |

The figures are the share of related failures caught, such as two people cancelling at once. The first row used the checklist alone, and the other two used the exact 2.1.2 rule. Version 2.1.3 corrects the wording of the second check. Version 2.1.4 narrows when the checks apply. In [small checks](VERIFICATION.md) each did no worse than the version before it on related failures.

- **It costs more.** Sessions on risky fixes cost about 30 to 130 percent more, because the agent checks more. A one-word typo fix cost 3 percent more.
- **Earlier versions did not help.** The 2.1.1 rule showed no benefit over plain Claude Code, and agents never ran its commands. In a v1.3.0 pilot, both sides solved 74 of 77 runs and ScopeKit cost more in 57 pairs.
- **The scope is small.** We wrote the test apps ourselves, used one client and ran few sessions. One comparison departed from its plan. No benefit has been shown for Cursor, Codex or large codebases.

Read the [Aware benchmark](benchmarks/aware_ab/README.md), [v1.3.0 pilot](benchmarks/agent_ab/results/final.md), [offline measurements](benchmarks/README.md), [verification report](VERIFICATION.md) and [CI workflow](.github/workflows/ci.yml).

## Available on Agensi

ScopeKit is also available for free on Agensi, an AI agent skills marketplace.

[![Available on Agensi](https://img.shields.io/badge/Get_ScopeKit_on-Agensi-8B5CF6?style=for-the-badge)](https://agensi.io/skills/scopekit)

## License, contributing and acknowledgements

ScopeKit is available under the [MIT license](LICENSE). Eight workflows are adapted from pstack, with [credits and notices](NOTICE.md).

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)
