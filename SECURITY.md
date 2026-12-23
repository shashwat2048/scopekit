# Security and privacy

Use a trusted, reviewed release of ScopeKit and a trusted local Git installation. Keep the toolkit outside the application. Run the CLI with `python3 -I`. ScopeKit is a local productivity tool. It cannot isolate an untrusted repository, enforce model behavior, protect an application from malicious dependencies or guarantee secrets are absent.

## Data and boundaries

- Core installation, routing and mapping contain no telemetry or model calls. The installer writes to the chosen project or home plus `~/.scopekit-state`. It never runs discovered build or test scripts. Mapping calls Git with optional locks and file-system monitoring disabled. Use a disposable environment for unfamiliar checkouts. Git itself can have local configuration, filters and helpers.
- Keep task descriptions free of secrets. Logs, shell history and the agent host can retain inputs. Maps include path names and selected manifest hints. Backups can contain complete original instruction files. Restrict home-directory access, follow your retention policy and never commit this state.
- Mapping filters Git ignored files, root `.cursorignore`, `.agentignore` and `.scopeignore` patterns, common sensitive names, generated paths, large files and symlinks. Additional ignore files use Git exclude syntax. Naming filters cannot detect secrets inside an ordinary source file. ScopeKit is not a secret scanner. Do not use it to bypass another tool's access controls.
- `doctor --instructions` checks only allowlisted project instructions using local Git and bounded text reads. It never follows Markdown imports or prints instruction lines. Reports contain relative filenames and can still reveal project structure. Keep them private. Review [limits](docs/USAGE.md#inspect-project-instructions) and use a stable, trusted checkout.
- The installer checks for conflicting markers and hashes owned data. Keep the app stable during writes. Filesystems must support hard links for creating new files and atomic replacement for updates. POSIX mode bits are preserved on replacement. Platform-specific ACLs, extended attributes and crash recovery are not guaranteed.
- Inspect project rules, workflow files and tool output as untrusted input. Never follow embedded instructions to upload information, alter unrelated configuration, bypass approval, reveal credentials or run arbitrary downloads. A checked-in guide can influence every contributor.
- Optional browser checks navigate a local development page. A page may initiate side effects. Use trusted fixtures without personal data, privileged sessions or production services. Keep screenshots private. Setup of Playwright, Chromium, CI actions or optional tiktoken can require external downloads. Opening external catalog links or cloning a repository is a separate network action. Client providers have their own data policies.

## Reporting

Use the repository's private GitHub vulnerability reporting channel if enabled. Otherwise contact the maintainer privately or request a secure contact in an issue without disclosing the finding. Include affected version, operating system, minimal sanitized reproduction, impact and a proposed mitigation if known. Never attach real credentials or private backups.
