# Client support and instruction precedence

Standalone commands need no client setup. The optional installer targets standard user directories and ordinary repository roots. **Fully supported** means the documented operation was exercised end to end here. **Partial** means documented integration with file-level tests. **Experimental** covers changing or ambiguous discovery. **Untested** means no runtime validation. None of the external agents were launched in the release environment.

| Target | Project instruction | Personal instruction under home | Support and evidence |
| --- | --- | --- | --- |
| Local Python CLI | `.scopekit/` | `.scopekit/` | Local macOS file operations exercised in 1.3.1. Earlier releases also tested Linux. See [verification](../VERIFICATION.md) |
| [Cursor](https://cursor.com/docs/context/skills) | `AGENTS.md` | `.scopekit/CURSOR.md` copied manually to User Rules | Partial. Existing Cursor rules remain in place. Check [rules](https://docs.grok.com/build/agents-window/rules) in your build |
| [OpenAI Codex](https://developers.openai.com/codex/guides/agents-md/) | `AGENTS.md` | `.codex/AGENTS.md` | Partial. Root and home overrides can shadow these files. Nested instructions and byte limits matter |
| [Claude Code](https://code.claude.com/docs/en/memory) | `.claude/rules/scopekit.md` | `.claude/rules/scopekit.md` | Partial. Uses a named rule alongside existing CLAUDE.md files. Check imports and any AGENTS fallback |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) | `.github/copilot-instructions.md` | `.copilot/copilot-instructions.md` | Partial. Other Copilot surfaces may use different settings or omit instruction types |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | `GEMINI.md` | `.gemini/GEMINI.md` | Partial. Verify workspace trust, context file configuration and nested instructions |
| [Windsurf / Cascade](https://docs.windsurf.com/windsurf/cascade/memories) | `AGENTS.md` | `.devin/global_rules.md` | Experimental. Current documentation redirects to Devin. Check your build before using personal scope. Older installations can differ |
| Other clients | `AGENTS.md` | `.scopekit/GENERIC.md` for manual import | Untested. Files are available to any reader with permission |

## One source per scope

Selecting several project agents shares one AGENTS block wherever applicable. The Claude, Gemini and Copilot adapters become short conditional pointers to the same `.scopekit/CORE.md` when the common block is present. Each pointer preserves scope and failure checks even if the shared guide is shadowed. It suggests reading CORE only when needed and absent. A Claude-only project gets the compact guide directly, as do other clients without a shared block. No client needs to preload every workflow. Personal adapters live in separate client locations.

Version 2.0.0 adds the optional focused profile and preserves existing adapter markers, 27 workflows and prior profile membership. The optional references live under their owning workflow and travel with native wrappers through the existing relative instructions. Preview `update --dry-run` in the original scope. Keep custom subsets by omitting profile, skills, native and agent flags. No browser, design account or additional runtime is required for routing.

Check nested guidance from the project root down to the file being changed. An existing import or higher-priority override can still duplicate or suppress instructions. If both scopes exist, prefer the project copy. Avoid installing both scopes for the same client unless you have checked its resolved context. `doctor` reports when a project install overlaps a personal one, including Aware. It also lists rule files in `.cursor/rules` that mention ScopeKit but differ from the current Aware rule. It cannot see text pasted into Cursor User Rules. ScopeKit cannot see rules stored in a client UI.

The installer refuses a nonempty root Codex override for that scope and nonstandard global `CODEX_HOME` or `CLAUDE_CONFIG_DIR` for the corresponding agent. Use project scope or handle custom locations manually. Remote containers, WSL, remote agents and editor extensions may use different home directories. Run installation in the environment that reads the instructions.

## Native discovery

The ordinary installation is portable Markdown. Descriptive selection works through instructions with native pickers off. To add picker files, preview one of the following for a project you own.

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" update --native agents --dry-run
python3 -I "$SK" update --native claude --dry-run
```

- `agents` writes small wrappers in `.agents/skills/NAME/SKILL.md`. Consult [Codex](https://developers.openai.com/codex/skills/), [Gemini](https://geminicli.com/docs/cli/skills/), [Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills), [Cursor](https://cursor.com/docs/context/skills) and [Windsurf](https://docs.windsurf.com/windsurf/cascade/skills) for the discovery paths in your client.
- `claude` targets [Claude Code](https://code.claude.com/docs/en/skills) using `.claude/skills/NAME/SKILL.md`. Other clients may also scan this directory.
- `off` removes locally owned wrappers on update. Only one picker directory is managed per scope. Existing names are preserved. Do not copy both sets into the same discovery tree.
- Wrappers point at canonical instructions. The eight pstack adaptations and repo-map restrict implicit native invocation where supported. The guide can still select the corresponding Markdown directly. Clients that index descriptions may spend extra context on them. Slash commands and picker behavior vary.

## Five-minute client acceptance test

Start a fresh trusted chat in a disposable project. Ask which instructions actually loaded and where they came from, with no edits. Check for duplicate imports. For personal Cursor use, replace the previous pasted ScopeKit rule after an update or rollback. A spelling correction should require none. A duplicate retry should identify a durable invariant. A design-only request should avoid edits. Confirm nested rules still apply. If using native discovery, check that one entry resolves the actual body. Record the client, version, scope, selected file and result before claiming compatibility.
