# ScopeKit

Give Cursor, Claude Code or Codex a map of your repo and a way to choose which files, workflows and tests matter for each task.

## Quick start

**Open your project in agent mode and paste this.** You’ll need Git and Python 3.10+. The default setup applies to this project only.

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

The full setup adds `.scopekit/`, a managed section in `AGENTS.md` and a Claude rule. The private map and backups stay in your home directory. Review the diff before sharing it with your team.

**Want to try it without changing your repo?** Once you have the reviewed toolkit at `~/scopekit`, run these from your application root. Replace `list_books` with a function in your project.

```sh
python3 -I ~/scopekit/kit.py map
python3 -I ~/scopekit/kit.py find list_books
```

On the [practice project](docs/USAGE.md#practice-on-a-disposable-project), the second command finds the function in `catalog/api.py` and its use in `tests/test_catalog.py`.

**Already set up?** [Update an installation](#install-or-upgrade) · [Use across repos](prompts/SETUP.md#3-personal-setup-across-repositories) · [Try a disposable project](docs/USAGE.md#practice-on-a-disposable-project)

**New in 1.2.0** · Use [five focused frontend references](FRONTEND.md#focused-references) to choose a layout, compare a screenshot, follow local design decisions or check a dialog. The router suggests guidance without starting a browser or installing anything.

## Try it on a real task

Start a fresh chat after setup. Pick one request and check the answer against your code.

| Ask your agent | What a useful answer includes |
| --- | --- |
| “Trace one form submission from the button to the database. No edits.” | The component, request, handler and write location, with file paths. Any missing steps are marked. |
| “Can two deliveries of this webhook charge someone twice? Review only.” | The duplicate path, the safeguard or gap, and a test that would demonstrate it. |
| “Redesign this page with the same copy and links.” | A layout based on the real content, mobile and desktop checks, and a list of anything the agent couldn’t verify. |
| “Fix the typo in the footer.” | One small edit and a focused check. |

## How it works

The full-stack guide is **320 words**. It points the agent to **27 optional workflows** for frontend, backend and full-stack tasks. The agent decides what to read. The optional `route` command suggests a starting point using English patterns and file hints. It can miss intent and never grants permission to edit.

The CLI runs locally. It makes no model calls and installs no application dependencies. Actual context use depends on your client, model and task. [See what we measured](benchmarks/README.md).

## Install or upgrade

**Upgrading a project with a local receipt?** Point `SK` at a reviewed 1.2.0 checkout. In the application root, preview the update and inspect the paths before applying it. Leave profile and agent flags out to keep the previous choices.

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" update --dry-run
python3 -I "$SK" update
python3 -I "$SK" verify
python3 -I "$SK" doctor
```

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
| Preview an update using a newer trusted checkout | `update --dry-run` |
| Preview removal | `uninstall --dry-run` |

Use the original installation scope. Personal installations use `--global` and require a manual step for Cursor User Rules. Check [existing rules and recovery](docs/USAGE.md#ownership-and-recovery) before changing an older setup.

## Guides

[Seven setup prompts](prompts/SETUP.md) · [Client support](docs/COMPATIBILITY.md) · [CLI and profiles](docs/USAGE.md) · [Frontend](FRONTEND.md) · [Backend](docs/BACKEND.md) · [Verification](VERIFICATION.md)

[MIT license](LICENSE) · [Credits including eight adapted pstack workflows](NOTICE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

![ScopeKit wordmark with a cartoon kitten looking through a purple telescope, captioned 27 workflows for AI coding agents](ScopeKit-Kitten.png)
