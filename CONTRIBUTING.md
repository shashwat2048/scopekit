# Contributing

Begin with one real failure or missing project pattern. Share a minimal synthetic example and what would count as a fix. Reuse an existing workflow before adding another. Do not submit private code, logs or captured production traffic.

## Run locally

Use Python 3.10+, Git and Node.js 20+ for the complete offline suite. Python and Git alone cover core behavior. A new checkout requires no project package installation.

```sh
python3 -I scripts/check.py
python3 -m unittest discover -s tests -v
python3 -I benchmarks/run.py --check
git diff --check
```

See the [browser fixture](FRONTEND.md#check-a-page) for optional Chromium coverage. CI provides an isolated browser job and separate operating-system checks.

## Change a workflow

1. Add one positive routing case and a near miss in [adaptive.json](benchmarks/adaptive.json). Check the mode, primary choice, risk, permissions and any secondary workflows.
2. Update [skills.py](engine/skills.py), [router.py](engine/router.py) and the smallest relevant file in `skills/`. Keep metadata short. Include purpose, skip conditions, concrete actions, output and verification. Keep large references beside the workflow.
3. Exercise minimal and selective profiles. Preserve read-only requests and avoid automatic delegation. Confirm other skills still work when optional neighbors are absent.
4. Generate `python3 -I benchmarks/run.py` output to a fresh temporary path outside the tree. Check the exit code and inspect the diff before updating the saved report and documentation. Preserve changes by other contributors. Preserve licensing information. For installer work add failure and recovery tests against a temporary home.

Explain the observed problem, smallest change, checks run, missing evidence and rollout implications in your pull request. Disclose external code and its license. Use [security reporting](SECURITY.md) for sensitive findings.
