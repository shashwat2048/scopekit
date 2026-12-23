# ScopeKit

Local, on-demand navigation and engineering checks for Git repositories. Find code, trace dependencies and review changes from a trusted checkout. Standalone use adds no agent instructions, registers no skills and runs no background process. When unused it adds zero ScopeKit instruction context. It does not automatically change agent behavior.

## Quick start

From your application's Git root, with Git and Python 3.10+ available, run just the command you need. These instructions cover 2.0.0. Use the actual path to your reviewed [ScopeKit checkout](https://github.com/shashwat2048/scopekit.git) outside the application.

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" changes --limit 8
python3 -I "$SK" find reserve --in-dir catalog --limit 5
python3 -I "$SK" outline catalog/stock.py
python3 -I "$SK" deps catalog/api.py
python3 -I "$SK" tests catalog/stock.py
```

Replace the [practice project](docs/USAGE.md#practice-on-a-disposable-project) names with yours. Omit `--in-dir` for a wider search. Test paths are candidates. Check the assertions.

- `map --in-dir catalog` shows an optional overview. Only `map --write` requests a private cache.
- `doctor` checks local setup and possible overlaps, including personal locations. `doctor --instructions` audits project rules only.
- `changes` includes untracked files. Use `changes --base main` for a local merge-base comparison.

## Optional specialists

Run `python3 -I "$SK" skills --profile focused` to list four workflows. Read just one with `python3 -I "$SK" skills backend-systems`.

| Workflow | Use for |
| --- | --- |
| [repo-map](skills/repo-map/SKILL.md) | Unfamiliar code and test locations |
| [backend-systems](docs/BACKEND.md) | Transactions, retries and recovery |
| [ss-fullstack](skills/ss-fullstack/SKILL.md) | Contracts across client and server |
| [ui-review](FRONTEND.md) | Rendered behavior, accessibility and parity |

Copy this into an agent chat for a one-off review.

> Review the checkout changes without editing files. Use `python3 -I "$HOME/scopekit/kit.py" skills backend-systems` if helpful. Check concurrent cancellation and rollback. Cite the relevant code and missing tests.

All 27 workflows, design references and explicit `route` suggestions remain available. No task requires a workflow, routing or a map.

## Install or upgrade

Only [install](docs/USAGE.md#choose-a-scope) if you want persistent instructions. Preview with `python3 -I "$SK" install --profile focused --no-map --dry-run`. Existing users can preview `update --dry-run` without changing saved choices.

To switch a personal installation to standalone, inspect the preview before applying it.

```sh
python3 -I "$SK" doctor --global
python3 -I "$SK" uninstall --global --dry-run
python3 -I "$SK" uninstall --global
```

Remove only manually pasted ScopeKit text from Cursor User Rules. Start a fresh chat. For project installs, run the same commands at the project root without `--global`. Stop on conflicts or missing ownership. See [rollback](docs/USAGE.md#ownership-and-recovery).

## Evidence

The [1.3.0 pilot](benchmarks/agent_ab/results/final.md) found 74/77 matched solves in both groups. ScopeKit cost more on 57 pairs and took longer on 51. Those sessions did not measure 2.0.0. [Offline measurements](benchmarks/README.md) · [Verification](VERIFICATION.md)

[Client support](docs/COMPATIBILITY.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [License](LICENSE) · [Credits](NOTICE.md)
