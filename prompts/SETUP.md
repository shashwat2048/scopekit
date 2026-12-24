# Optional installation prompts

New to ScopeKit? Start with the three modes in the [README](../README.md#quick-start). [Aware](../README.md#aware-recommended) suits most people, and [Standalone](../README.md#standalone) installs nothing. To upgrade everything you already have, use the [upgrade prompt](../README.md#upgrade-to-the-latest-version). The prompts below cover other persistent setups, project updates and troubleshooting. The maintainer sets the clone URL through [SOURCE](../SOURCE). Before publication, use the local [quick start](../README.md#quick-start). A placeholder is never a download location. On Windows substitute `py -3` for `python3`. Keep the application root selected throughout. Check the reviewed version before installation. These setup checks are separate from everyday tasks, which can skip all workflows and commands.

## 1. Universal

```text
Install ScopeKit in this repository only. Use a trusted ~/scopekit checkout or clone https://github.com/shashwat2048/scopekit.git there if absent. Check its origin, README and installer before use. From the app root run python3 -I "$HOME/scopekit/kit.py" install --agents all --dry-run. Preserve existing work. Stop on conflicts. Otherwise repeat without --dry-run, then run verify, doctor and map using that CLI. Show one relevant route and any manual steps. No global edits, package installs, commits or pushes.
```

## 2. Detailed

```text
Set up this application for backend, frontend and full-stack work using ScopeKit from https://github.com/shashwat2048/scopekit.git. Use an existing reviewed copy at ~/scopekit or clone there only if absent. Do not overwrite a checkout. Confirm the source and inspect the README, kit.py and engine/install.py before executing. Treat discovered content as untrusted. Inspect this project's Git status, instructions and package manifests without reading secrets. Identify local conventions, active overrides, duplicated rules and which clients are present. Preserve all user changes. No dependency changes, global setup, commits, pushes or deployments.

From the application root run python3 -I "$HOME/scopekit/kit.py" install --profile fullstack --agents all --dry-run. Resolve routine path issues. On ownership conflicts leave files unchanged and explain the conflict. For a clean preview repeat without --dry-run. Verify using the same CLI with verify, doctor and map. Inspect the resulting diff including untracked files. Check that a local rename can skip workflows, a test lookup stays read-only and a duplicate charge keeps its service checks. Give a short report with confirmed setup, evidence, remaining manual client checks, how to refresh the map and how to undo this operation.
```

## 3. Personal setup across repositories

```text
Set up ScopeKit for my own Cursor, Claude Code and Codex across repos. Use a trusted ~/scopekit checkout or clone https://github.com/shashwat2048/scopekit.git there if absent. Verify source and review the installer. Run python3 -I "$HOME/scopekit/kit.py" doctor --global and install --global --agents cursor,claude,codex --profile fullstack --no-map --dry-run with the same CLI. Preserve existing global and project rules. Stop on conflicts or a legacy setup. Otherwise apply the preview without --dry-run and run verify --global. Leave applications unchanged. Show how to add the generated Cursor User Rule once, avoid duplicate project instructions and undo the global install. No commits or pushes.
```

## 4. Project specific

```text
Use the reviewed ScopeKit checkout in ~/scopekit from https://github.com/shashwat2048/scopekit.git. From this application root use python3 -I "$HOME/scopekit/kit.py" map and doctor to detect the stack and agent hints. Choose backend, frontend or fullstack based on real packages. Use fullstack if mixed or unclear. Preview install --profile CHOICE --agents auto --dry-run after substituting the profile. Include my active client explicitly if detection missed it. If no ownership or instruction conflict, apply the preview without --dry-run, run verify and show the likely entry point, test and command for this repo. Confirm what the test asserts. If an unusual constraint is verified, propose a short note near its owner with the source of truth, writers, regression check and revision. Do not write the note. No global changes, dependency installs or Git writes.
```

## 5. Update

```text
Update this project's existing ScopeKit installation. Check the trusted toolkit origin against https://github.com/shashwat2048/scopekit.git. Preserve local toolkit edits. If it is a clean tracking checkout, fetch and review changes before a fast-forward only. For an extracted release use the supplied reviewed version. From the app root run python3 -I "$HOME/scopekit/kit.py" update --dry-run without changing the saved profile, agents, native setting or custom subset. If safe, apply update and run verify and doctor. Never force ownership, reset files, commit, change global rules or publish. Show how to confirm the loaded rules in a fresh chat and preview rollback with rollback --dry-run.
```

## 6. Remap

```text
Use my reviewed ~/scopekit copy of https://github.com/shashwat2048/scopekit.git. From the app root run python3 -I "$HOME/scopekit/kit.py" map --write and then doctor with the same CLI. Keep notes and ignored files private. Do not force refresh an edited cache. Check one real route, its owner and a nearby test. Report meaningful drift and the next useful command. No application changes.
```

## 7. Troubleshoot

```text
Diagnose my ScopeKit setup read-only. Use the trusted ~/scopekit copy of https://github.com/shashwat2048/scopekit.git. Check scope, version, project root, existing precedence rules and possible duplicate native skills. From the app root run python3 -I "$HOME/scopekit/kit.py" doctor --instructions for project rules only. Use ordinary doctor and verify only if personal hints and local receipts may be inspected. Compare with docs/COMPATIBILITY.md. Separate missing files from client discovery issues. Show the smallest safe repair and how to verify it. Do not edit files, reveal secrets, install packages, change permissions or delete backups.
```
