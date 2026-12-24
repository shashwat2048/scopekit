# Operating ScopeKit

[Quick start](../README.md#quick-start) · [Agent prompts](../prompts/SETUP.md) · [Client matrix](COMPATIBILITY.md) · [Recovery](#ownership-and-recovery)

## Choose a scope

Keep the trusted toolkit directory separate. Set `SK="$HOME/scopekit/kit.py"` in each shell or use its actual absolute path. All examples below run at the **application root**. On Windows use `$SK = "$HOME\scopekit\kit.py"` in PowerShell and replace `python3` with `py -3`. Use `--target "path with spaces"` after the subcommand to choose another application.

- **Standalone** needs only the trusted checkout. Start with the [Standalone prompt](../README.md#standalone). No installation, persistent rules or client setup is needed.
- **Project** is the default scope only when you explicitly install. The installer adds a self-contained `.scopekit` directory, plus instructions for the chosen clients. Use this for a team or to test safely.
- **Aware** is the smallest personal setup. It adds one short rule per client, copies no workflows and builds no map. Use the [Aware prompt](../README.md#aware-recommended). `--profile aware` requires `--global` and cannot be combined with native pickers or `--skills`.
- **Personal** with copied workflows uses your home directory. Run `python3 -I "$SK" install --global --profile focused --agents cursor,codex,claude --no-map --dry-run`. Review the preview before applying it. Cursor User Rules require a manual step. Private maps are optional. Global install without `--no-map` also maps the current Git root if present.
- **Existing custom setup** deserves a preview. Run `doctor` and `install --dry-run` first. There is no automatic migration of older Devkit content. Preserve prior hooks and maps, compare overlapping triggers and choose a single instruction source. Do not paste a second personal rule over the old one.

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" --version
python3 -I "$SK" install --help
python3 -I "$SK" install --profile backend --agents codex,claude --dry-run
python3 -I "$SK" install --profile frontend --agents cursor --native agents --dry-run
python3 -I "$SK" install --profile custom --skills designer,animator,ui-review --dry-run
```

Use `--profile focused --no-map` for just repo-map, backend-systems, ss-fullstack and ui-review. For compatibility, an explicit install without flags still defaults to fullstack, agent detection and native picker files off. Detection uses executable names, agent folders and selected environment hints. A generic project falls back to `AGENTS.md`. Stack detection informs navigation and can break routing ties. It never removes workflows just because the other side of an app is missing. A new directory without Git can still receive instructions. Use `--no-map` to skip Git entirely. The installer never runs project scripts.

## Follow a single task

A clear local task needs no setup command, map, workflow or fixed number of reviews. Follow the project's rules and verify the affected behavior. A risky change can be small. For a wallet retry, identify the durable operation ID separately from the delivery ID, trace every writer and check replay, competing updates and recovery against committed state.

Read one workflow from the trusted checkout with `python3 -I "$SK" skills NAME`. It lists any companion notes, which you can print with `--ref`, such as `skills backend-systems --ref risk`. Installed copies live under `.scopekit` or `~/.scopekit`. For uncertain work, consult the installed index or try `route`. The optional `--skill` pins a lead. A quoted task can name stages such as `/ss-frontend /ui-review /designer`. The router suggests at most three workflows, keeping service and contract evidence for risky mixed work. Client slash syntax can differ. A name never starts a browser, installs a package or authorizes a write.

```sh
python3 -I "$SK" route "Rename a local variable" --file web/Form.tsx
python3 -I "$SK" route "Update fields" --file web/Form.tsx --file api/views.py --json
python3 -I "$SK" route "Which test covers checkout retries?" --json
python3 -I "$SK" route "Explain why a worker fails" --read
python3 -I "$SK" route "Review this service" --skill interrogate
python3 -I "$SK" route "Compare the designs" --mode architecture
python3 -I "$SK" skills --profile minimal
python3 -I "$SK" skills security-review
```

`route` prefers a local bundle at the target root, then a personal one, then the bundled catalog. `--global` restricts the configuration search to personal scope. `--profile` previews a built-in profile. `--read` prints selected workflow bodies and matching frontend guides from the trusted checkout. For eligible UI work, `--file` also checks package declarations by the first UI path. See [frontend references](../FRONTEND.md#choose-the-right-frontend-reference). Use the matching release. No mode, hint or file grants permission to edit. Supply a short sanitized description because terminal history can retain arguments.

| Mode | Typical decision |
| --- | --- |
| `quick` | Tiny isolated change. High-risk or ambiguous overrides can be declined |
| `standard` | Match a local implementation, follow the affected boundary |
| `investigation` | Trace ownership or decision history with evidence |
| `architecture` | Compare designs, state ownership and rollout |
| `design` | Choose hierarchy, interaction and motion for a real audience |
| `debugging` | Reproduce, locate the first divergence, verify the fix |
| `audit` | Explicit audit mode preserves read-only scope |
| `readiness` | Check compatibility, release risk, reversibility and monitoring |

The classifier recognizes common English patterns. It can miss negation, jargon and combinations. The agent should interpret the complete request and apply project policy. Triggers are guidance for a capable assistant. They cannot enforce behavior.

## Inspect project instructions

From a trusted Git root, run `python3 -I "$SK" doctor --instructions` or add `--json` for schema 1. This is a separate read-only command. Ordinary `doctor` includes personal discovery. The instruction audit rejects `--global`, home as the target, Git workspace overrides, indirect roots, linked worktrees with a Git file and unsafe ignore files. It requires Git. Neither routing nor installation runs it.

The allowlist covers root `AGENTS.md`, `AGENTS.override.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md` and immediate `.md` or `.mdc` files in `.claude/rules` and `.cursor/rules`. It checks project Git exclusions and each root `.cursorignore`, `.agentignore` and `.scopeignore` even for tracked files. It skips imports, skills, global configuration and UI state. Normal map exclusions still apply outside this explicit scan.

Exact current managed blocks are excluded from comparisons so intentional adapter copies stay quiet. The report counts files checked and lists relative paths, lines, codes and manual checks. `duplicate` compares substantive normalized lines across files. `override` identifies a nonempty root override. `fixed-repetition` and `eager-load` identify specific wording for repeated checks or compulsory ScopeKit reads. Check each finding against real invariants and client precedence before changing anything. Free-form contradictions, paraphrases and what a running client actually loads are beyond this check.

Each rule directory is skipped above 128 entries. The audit considers at most 32 eligible paths, 64 KiB per file and 64 findings. It skips links, multi-link files, non-text, malformed UTF-8 and suspicious or unsupported names. `truncated` reports safety or size limits. A clean result applies only to the inspected subset.

## Reference lookup

Run `python3 -I "$SK" library playwright-cli --guide` to read one offline procedure. The five [focused references](../FRONTEND.md#focused-references) support natural names and hyphenated keys. Route JSON keeps `resources` as catalog labels and `guides` as keys. The text view shows the owning workflow's relative path. A custom install can use its own references independently. Manual stages are bounded to three. Keep critical service checks when combining layers.

Only an eligible UI route looks for DESIGN.md. Supply a project-relative UI file to select a package. Without a hint only the Git root is considered. The router reports the path of one nonempty UTF-8 file up to 64 KiB after ignore and link checks. File contents stay out of the response. For a new path with custom ignore files, supply an existing neighboring UI file to establish scope. No design document is generated or executed.

## Practice on a disposable project

Run from the toolkit root on macOS or Linux. These commands make a unique local demo with an intentionally simplified in-process catalog and a static UI. They never stage application changes.

```sh
SK="$PWD/kit.py"
DEMO="$(mktemp -d)/reading room"
python3 -I benchmarks/lab.py "$DEMO"
(
  cd "$DEMO" || exit 1
  python3 -I "$SK" map --in-dir catalog
  python3 -I "$SK" find reserve
  python3 -I "$SK" outline catalog/stock.py
  python3 -I "$SK" deps catalog/api.py
  python3 -I "$SK" tests catalog
  python3 -I "$SK" changes --limit 5
  python3 -I "$SK" doctor
  python3 -m unittest discover -s tests
)
```

Try “Two workers reserve the final unit. Reproduce and fix this in one process.” The entry point is `catalog/stock.py`. The expected property is one successful reservation. The starter tests do not cover the race. See [the evaluation exercise](../benchmarks/README.md) for scoring.

## Maps and project knowledge

- `map` shows relevant names, package roots, build and test hints. `map --write` caches it privately. Scope with `--in-dir web` or adjust `--limit` between 1 and 100. Narrow maps print only. Bare `map` can reuse an unchanged snapshot.
- `find SYMBOL` finds likely declarations and references. `outline PATH` uses Python AST or an approximate JavaScript/TypeScript parser. `deps PATH` lists direct imports with possible local matches. `tests PATH` ranks tests by filename overlap. Confirm coverage and aliases in the source.
- `changes` compares the working tree with HEAD and includes untracked paths. `changes --base main` uses the merge base where that local ref exists. Inspect staged changes separately. Unsupported file types show paths only. Deleted files with extra ignore filters may be omitted.
- Commands use Git-root-relative paths. Git inventory is refreshed, then per-file size and timestamp signatures let ScopeKit reuse cached manifest analysis. Symbol queries still scan eligible source in the chosen area. This is a static overview. It cannot prove runtime architecture, framework versions or command success.
- `doctor` checks map freshness, competing client files and simple relative links in key guides. It cannot certify the factual accuracy of prose. Verify the owning code and test when a guide changes. Use [domain](../templates/domain.md), [decision](../templates/decision.md) and [handoff](../templates/handoff.md) notes only for durable information. On resumption check status and delta against the recorded revision before reopening source.

For onboarding, start with the closest owner and one test. A ranked path is a lead. Read the assertion and confirm the actual test command. Propose a short package note only when a verified constraint is hard to infer. Record the evidence path and symbol, source of truth, other writers, failure case, check and revision. Keep notes out of generated files. Never auto-import them or write guesses into team guidance.

## Ownership and recovery

Managed sections start with `<!-- scopekit:start -->` and end with `<!-- scopekit:end -->`. Put your instructions outside those markers. Own project notes belong outside `.scopekit`. Installation uses a preflight check, a scoped lock, snapshots, per-file replacement and restoration on handled write failures. It refuses altered managed bytes, unknown collisions, linked destinations and ambiguous markers. A power loss can interrupt a multi-file operation.

The receipt lives in `~/.scopekit-state/<project-path-hash>/owned.json` or `~/.scopekit-state/global/owned.json`. Private `undo-*` directories hold numbered originals and a record. Cache files are `map.json` and `map.md`. They can contain sensitive names or instruction text. Do not commit or share this folder.

```sh
# Keep the original selection when moving to a newer release.
python3 -I "$SK" update --dry-run
python3 -I "$SK" update
python3 -I "$SK" verify
python3 -I "$SK" doctor
```

For a personal receipt add `--global` to each command, including rollback, and use `--no-map` on both updates to leave the current project's map alone. Replace the prior ScopeKit text in Cursor User Rules after updating or rolling back. In a fresh session confirm the actual paths and try a simple lookup without edits.

- Repeating a successful install with the same options reuses the receipt. `update` preserves unspecified choices and requires a receipt. Existing configuration URLs are never fetched by this command. Obtain a reviewed release separately.
- `rollback --dry-run` previews **one** undo. `rollback` restores the most recent completed transaction if all affected paths still match. A second rollback undoes that rollback. It does not walk backwards through history. Switch to the matching source release to verify restored older files.
- `uninstall --dry-run` previews removal. `uninstall` removes owned files and sections. Existing human text survives. Remove manually pasted rules separately. Empty directories, maps and private backups can remain for recovery. Retire the correct state directory only after you no longer need undo.
- A checkout moved to another path or shared with a teammate lacks the original local receipt. Continue using the checked-in rules. Update them from the original maintainer checkout. Do not copy receipts across trust boundaries or delete unowned files to force a reinstall.

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| No Git root | Use the root with `.git`, install Git for navigation, or choose `--no-map` |
| Existing section, changed file or override | Inspect the named path, review the diff and recover intended edits outside the markers. Restore the exact managed version from a trusted copy before retrying |
| Another operation or interrupted write | Confirm no writer is active. Compare the newest undo record, numbered originals and current hashes. Resolve any partial change before removing a stale lock directory |
| Cached map edited or stale | Preserve private notes elsewhere. Run `map --write`. Use `map --write --force` only to rebuild that private cache after review |
| Wrong workflow | Check `route --json` with a precise task and path. Use `--skill` or ask the agent to read the exact file. Check the installed profile |
| Missing browser | Static HTML inspection works without it. Follow the [browser setup](../FRONTEND.md#check-a-page) to test a trusted local development server |
| No metadata or picker entry | Check the installed scope, client trust, client version and [native discovery](COMPATIBILITY.md). Start a new chat |
| Long map or slow search | Narrow to a package. Use `.scopeignore` for bulky or sensitive paths and refresh the map |

For a custom fork, change the policy template, registry and selected skill files in source. Run the [contributor checks](../CONTRIBUTING.md) and preview an update. Avoid hand-editing generated files.
