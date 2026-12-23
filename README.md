# ScopeKit

ScopeKit helps coding agents trace unfamiliar code, check risky changes and verify web interfaces. Use it from a trusted checkout or install a small guide for Cursor, Claude Code, Codex and other clients. If you already know where to make a simple change, go straight there.

## Quick start

**For a new project installation**, open your project in agent mode and paste this. You’ll need Git and Python 3.10+. The default setup applies to this project only.

```text
Set up ScopeKit in this Git project only.
Clone https://github.com/shashwat2048/scopekit.git into ~/scopekit
outside the project, or verify and reuse the existing checkout.
Inspect the installer. From the project root, run
python3 -I ~/scopekit/kit.py install --agents cursor,claude,codex --dry-run
Use py -3 and the full path on Windows. Preserve my rules and local work.
Stop on conflicts or an existing installation. If the preview is clean,
repeat without --dry-run. Then run verify, doctor and map with the same CLI.
Use the map to show me one real entry point, a related test if one exists,
and how to run it. Don’t edit app code, change global settings, commit or push.
```

Check the reviewed checkout with `python3 -I ~/scopekit/kit.py --version`. These instructions cover 1.3.1. A clone follows the default branch, so check the Git revision too when comparing routing behavior.

The full setup adds `.scopekit/`, a managed section in `AGENTS.md` and a Claude rule. The private map and backups stay in your home directory. Review the diff before sharing it with your team.

**Want to try it without changing your repo?** Once you have the reviewed toolkit at `~/scopekit`, run these from your application root. Replace `list_books` with a function in your project.

```sh
python3 -I ~/scopekit/kit.py map
python3 -I ~/scopekit/kit.py find list_books
```

On the [practice project](docs/USAGE.md#practice-on-a-disposable-project), the second command finds the function in `catalog/api.py` and its use in `tests/test_catalog.py`.

**Already set up?** [Update an installation](#install-or-upgrade) · [Use across repos](prompts/SETUP.md#3-personal-setup-across-repositories) · [Try a disposable project](docs/USAGE.md#practice-on-a-disposable-project)

**New in 1.3.1** · The optional router recognises more access reviews, schema changes and troubleshooting questions. A simple version bump or a variable rename in one file can skip workflows. See the [benchmark results](benchmarks/agent_ab/results/final.md) for measured trade-offs.

Routine edits and simple questions can skip the router, map and workflows. For a read-only check of possible duplication, overrides and repeated checks in project rules, run `python3 -I ~/scopekit/kit.py doctor --instructions`. See [coverage and limits](docs/USAGE.md#inspect-project-instructions).

## Try it on a real task

Start a fresh chat after setup. Pick one request and check the answer against your code.

| Ask your agent | What a useful answer includes |
| --- | --- |
| “Trace one form submission from the button to the database. No edits.” | The component, request, handler and write location, with file paths. Any missing steps are marked. |
| “Can two deliveries of this webhook charge someone twice? Review only.” | The duplicate path, the safeguard or gap, and a test that would demonstrate it. |
| “Redesign this page with the same copy and links.” | A layout based on the real content, mobile and desktop checks, and a list of anything the agent couldn’t verify. |
| “Fix the typo in the footer.” | One small edit and a focused check. |

## How it works

Every profile uses the same **83-word guide**. The full-stack profile makes 27 workflows available, including [five focused frontend references](FRONTEND.md#focused-references). Open a known `.scopekit/skills/NAME/SKILL.md` directly. The optional `.scopekit/INDEX.md` lists only installed names. Keep unusual business constraints beside the code using a [short domain note](templates/domain.md).

The optional `route` command uses English patterns and file hints. It can miss intent and never grants permission to edit, run tools or make external changes. For example, locating a checkout test is read-only. Fixing a replayed charge also calls for evidence about all writers and the durable operation ID.

The CLI runs locally. It makes no model calls and installs no application dependencies. Actual context use depends on your client, model and task. [See what we measured](benchmarks/README.md).

## Install or upgrade

**Upgrading a project with a local receipt?** Point `SK` at a reviewed 1.3.1 checkout. In the application root, preview the update and inspect the paths before applying it. Omit agent, profile, skill and native flags to keep all saved choices. Keep the previous CLI for rollback verification.

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" update --dry-run
python3 -I "$SK" update
python3 -I "$SK" verify
python3 -I "$SK" doctor
```

For a personal installation, use `update --global --no-map --dry-run`, then `update --global --no-map`, `verify --global` and `doctor --global` instead. Replace only the previous ScopeKit text in Cursor User Rules with the generated `~/.scopekit/CURSOR.md`. Start a fresh chat and [check the instruction sources](docs/COMPATIBILITY.md#five-minute-client-acceptance-test).

To undo the last successful change, preview `rollback --dry-run` and then run `rollback` in the same scope. Add `--global` to both for a personal setup. Verify with the restored release and refresh any pasted rule separately. Stop on ownership conflicts.

**First installation?** From the application root, with a reviewed checkout at `~/scopekit`, preview the project setup.

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" install --agents cursor,claude,codex --dry-run
```

If the preview looks right, repeat without `--dry-run`. Run `python3 -I "$SK" verify` and start a new chat. For Windows PowerShell use `py -3 -I "$HOME\scopekit\kit.py"` followed by the same arguments.

| Need | Command after `python3 -I "$SK"` |
| --- | --- |
| Refresh the private repo map | `map --write` |
| Locate a symbol | `find reserve` |
| Preview a workflow choice | `route "Fix a duplicate charge on retry"` |
| Check versions and duplicate skills | `doctor` |
| Inspect project instructions only | `doctor --instructions --json` |
| Preview an update using a newer trusted checkout | `update --dry-run` |
| Preview removal | `uninstall --dry-run` |

Use the original installation scope. Personal installations use `--global` and require a manual step for Cursor User Rules. Check [existing rules and recovery](docs/USAGE.md#ownership-and-recovery) before changing an older setup.

## Guides

[Seven setup prompts](prompts/SETUP.md) · [Client support](docs/COMPATIBILITY.md) · [CLI and profiles](docs/USAGE.md) · [Frontend](FRONTEND.md) · [Backend](docs/BACKEND.md) · [Verification](VERIFICATION.md)

[MIT license](LICENSE) · [Credits including eight adapted pstack workflows](NOTICE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

![ScopeKit wordmark with a cartoon kitten looking through a purple telescope, captioned 27 workflows for AI coding agents](ScopeKit-Kitten.png)
