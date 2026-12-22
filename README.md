# ScopeKit

**Give your coding agent the right workflow for the task.**

A typo needs a small edit. A retry that charges a customer twice needs a reproducible failure, a clear invariant and a concurrency check. ScopeKit helps an agent tell the difference before it reads dozens of files.

A small set of instructions routes real requests to **27 optional workflows**. The toolkit also maps unfamiliar projects, checks frontend work and asks the agent to review its own diff, fix confirmed defects and rerun relevant checks.

[Quick start](#quick-start) · [Agent prompts](prompts/SETUP.md) · [Compatibility](docs/COMPATIBILITY.md) · [Guide](docs/USAGE.md) · [Benchmarks](benchmarks/README.md) · [Verification](VERIFICATION.md)

## What happens when you ask for work

| Your request | First choice | Expected evidence |
| --- | --- | --- |
| Fix a typo in the footer | No workflow | Check the changed line |
| Explain how this API is wired | `how` | Entry point, owner and an example. No edits |
| Fix duplicate payments when a worker retries | `diagnose` → `backend-systems` → `tdd` | A failing reproduction, one durable effect and a passing regression test |
| Build a studio landing page with motion | `designer` → `ss-frontend` → `animator` | A product-specific layout, working interaction and reduced-motion fallback |
| Add an email field to the form and API | `ss-fullstack` | Compare the same valid and invalid payloads on both sides |
| Critique the mobile UI | `ui-review` | Viewport, obstacle and prioritized fix. No edits |

**Before**, you might describe a feature, ask for tests, then ask again for a critical review. **With ScopeKit**, ask once for the outcome and constraints. For example, “Keep the form input when the server rejects a duplicate address. Show a useful message and preserve existing clients.” The installed guidance includes the verification loop.

**Redesigning an existing site?** Start with the [redesign brief and upgrade check](FRONTEND.md#redesign-an-existing-site). Preserve the source copy, map each page to its output, and check the mobile layout and the first action. Astryx, shadcn/ui and Hairline have separate, optional field guides.

## Quick start

Use Python 3.10+ and Git for mapping. The installer uses the Python standard library. Keep ScopeKit **outside** the application. Inspect the files first. Use a trusted ZIP or checkout.

1. Extract the ZIP and move its `scopekit` directory to `~/scopekit`. If you already have a checkout there, keep it intact and use a different path.
2. Open a terminal **at your application's root**. For Cursor, Claude Code and Codex together, run one command.

```sh
python3 -I "$HOME/scopekit/kit.py" install --target . --agents cursor,claude,codex
```

For all six adapters substitute `--agents all`. Omit `--agents` to detect clients. Add `--dry-run` to see paths first. Add `--interactive` to choose a profile and confirm the file list.

On Windows PowerShell, with Python 3.10+ selected by the launcher, use the following.

```powershell
py -3 -I "$HOME\scopekit\kit.py" install --target . --agents cursor,claude,codex
```

3. Confirm the installation and **open a fresh agent chat**.

```sh
python3 -I "$HOME/scopekit/kit.py" verify
python3 -I "$HOME/scopekit/kit.py" route "Fix duplicate payments when a worker retries"
```

Ask the agent “Without editing anything, identify the installed workflow for a retry that charges twice. Cite the file and the first check you would run.” Confirm that it can read the file. Verification checks disk contents. Each client controls discovery and execution.

### Let your agent install it

From the application, paste this into Agent mode. The local version works before publication.

```text
Use my trusted ScopeKit folder at ~/scopekit. Review its README and installer. From this application's root, run python3 -I "$HOME/scopekit/kit.py" install --agents cursor,claude,codex --dry-run. Preserve existing rules and my work. If the preview is clean, repeat without --dry-run, then run verify, doctor and map with the same CLI. Report scope, detected stack, chosen files and a sample route. No global edits, dependency installs, commits or pushes. Stop on conflicts.
```

The [seven setup prompts](prompts/SETUP.md) also cover updates, global setup and repairs. For a published checkout, use the clone command below. The canonical clone URL is recorded in [SOURCE](SOURCE).

```sh
git clone https://github.com/shashwat2048/scopekit.git "$HOME/scopekit"
```

## Install or upgrade

The default **fullstack** profile keeps all workflows available on disk. Only the routing guide belongs in the normal instruction context. A Git project gets a private map. ScopeKit never installs application dependencies or stages files.

| Profile | Workflows | Use when |
| --- | ---: | --- |
| `minimal` | 4 | You want navigation, diagnosis, review and tests |
| `backend` | 19 | APIs, databases, jobs or infrastructure |
| `frontend` | 25 | Websites, application UI, motion or visual review |
| `fullstack` | 27 | Mixed work or repositories that change over time |
| `custom` | Your selection | You want explicit control over installed content |

Run each example independently from the application with `SK` set to the trusted CLI.

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" install --interactive
python3 -I "$SK" install --profile custom --skills diagnose,ss-review,backend-systems
python3 -I "$SK" install --global --agents codex,claude,cursor --no-map --dry-run
```

Global installation is personal. Remove `--dry-run` after reviewing the paths. **Cursor requires one manual step for global use**. Paste the generated `~/.scopekit/CURSOR.md` into User Rules once. Choose a single scope for each client where possible. See [global setup and precedence](docs/COMPATIBILITY.md).

For an upgrade, obtain and review the new toolkit release separately. Point `SK` to its `kit.py`. Keep the same target and scope. Check `doctor` for the previous receipt and version before updating. If you see a legacy installation or cannot find a receipt, read [the upgrade notes](FRONTEND.md#check-which-version-is-active). Rollback and uninstall are independent alternatives.

```sh
python3 -I "$SK" update --dry-run
python3 -I "$SK" update
python3 -I "$SK" verify
python3 -I "$SK" doctor
python3 -I "$SK" rollback --dry-run
python3 -I "$SK" uninstall --dry-run
```

Remove `--dry-run` from the **one** action you intend to apply. Include `--global` for a personal installation. Keep custom rules outside the managed markers. [Backup and recovery](docs/USAGE.md#ownership-and-recovery) explains how to handle conflicts or an existing team setup.

## How selection works

The agent reads a compact guide and makes a semantic choice using intent, paths and risk. It can ask the local CLI for a consistent second opinion. That optional classifier uses English patterns and file hints. It makes up to three automatic suggestions. You can explicitly request more stages. No model call is involved. **There is no background agent, prompt interception or automatic command execution.** The client and model must follow the guide.

```sh
python3 -I "$SK" route "Review this change" --file api/migrations/0008.py --json
python3 -I "$SK" route "Compare two ownership models" --skill architect --read
python3 -I "$SK" skills
```

- **Understand and plan** with sharpen, plan, how, why, teach, architect and interrogate.
- **Build and verify** with backend-systems, ss-frontend, ss-fullstack, diagnose, tdd, verification, ss-review, performance, security-review and maintenance.
- **Design** with designer, animator, design-library, visualize, sprite-stacking and ui-review. Use unslop to edit prose.
- **Navigate and deliver** with repo-map, docs and delivery.

The [backend guide](docs/BACKEND.md) covers Django, Python, PostgreSQL, Redis and Celery. The [frontend guide](FRONTEND.md) covers React, Next.js, TypeScript, Tailwind, 17 design checks, 24 resource choices and optional browser checks. The core works with other stacks. Detailed symbol navigation targets Python and JS/TS.

## Map an unfamiliar project

```sh
python3 -I "$SK" map --write
python3 -I "$SK" find reserve
python3 -I "$SK" changes
```

The map summarizes entry points, layers, likely tools, manifests and task names. Use `outline`, `deps` and `tests` to follow the smallest relevant path. The [walkthrough](docs/USAGE.md#practice-on-a-disposable-project) includes a runnable demo.

## What it costs in context

The rendered full-stack project guide measures **2,264 UTF-8 bytes, 320 words**. The 27 complete skill files total 56,119 bytes before supporting references. Client wrappers, user rules, native metadata, tool output and selected skills add context. See the [reproducible measurements](benchmarks/README.md). No productivity multiplier or model cost reduction has been measured.

## FAQ and troubleshooting

**Will it replace my current setup?** Project install appends marked sections, saves originals outside Git and refuses conflicting files. Existing instructions still influence the model. Try a disposable project first if you already have personal rules installed.

**Do I need to name a skill?** No. Describe what you want. To override the choice, say “Use architect for this design review only.” Native picker entries are optional.

**Which clients work?** Cursor, Claude Code, Codex, GitHub Copilot, Gemini CLI and Windsurf have adapter targets. Support varies by client and version. [Check the matrix](docs/COMPATIBILITY.md) before relying on automatic loading.

**Nothing changed in chat.** Run `doctor` and `verify` at the project root. Check workspace trust, overrides, nested rules and context limits, then start a new conversation. Try explicitly pointing at `.scopekit/CORE.md`. [More troubleshooting](docs/USAGE.md#troubleshooting).

**Can I share the setup?** Yes. Review generated changes before committing them. Coworkers can consume checked-in instructions without installing again. Private receipts, maps and undo snapshots stay in the installing user's home directory.

## Project

[Engineering notes](docs/RESEARCH.md) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changes](CHANGELOG.md)

[MIT](LICENSE). Includes eight adapted [pstack](https://github.com/backnotprop/pstack) workflows with their original licenses. See [acknowledgements](NOTICE.md).
