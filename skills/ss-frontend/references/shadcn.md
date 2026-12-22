# shadcn/ui · project-owned controls

Use the local implementations as the API. The registry may differ from this project's version, theme, primitive library, aliases and local fixes.

1. Locate the nearest `components.json` if present. Check the actual alias resolution, shared workspace packages, CSS entry, base, icon library and Tailwind version. Inspect the primitive file, barrel export, neighboring use and manifest. A project can use copied components without the CLI or configuration file.
2. If the project has a trusted installed CLI, `shadcn info --json` can identify the base and installed components. Keep output local and inspect only relevant fields. Confirm Base UI, Radix or another base from actual imports. Never assume `asChild`, `render`, event signatures, portal behavior or ref conventions carry across bases.
3. Reuse the existing component before adding another. Compose around a real task. A deletion confirmation needs an explicit target, cancel path and pending or rejected state. A combobox needs a label, keyboard selection, no-results feedback, a clear selected value and an escape path. For a small finite list, a native select may be sufficient.
4. If a missing primitive genuinely warrants an approved registry change, check the source and supported CLI version. Preview via `shadcn add dialog --dry-run` or inspect `shadcn add dialog --diff` where supported. Registry lookups may require network access. Inspect dependencies, aliases, CSS changes and exact file paths. Avoid overwrite flags, reinitialization and unreviewed third-party registries. Preserve local modifications.
5. Map surfaces, primary action, foregrounds, focus and error roles to the project's semantic tokens. One coherent type and spacing system should survive light and dark mode. Avoid repeating a stock card around every section.

**Verify** the actual primitive in the composed page. Check dialog title, focus entry and return, Escape, long text, touch, disabled and pending states, validation recovery and keyboard-only completion. Check the diff for unexpected CSS, dependency and generated-file changes.

[Configuration](https://ui.shadcn.com/docs/components-json) · [CLI](https://ui.shadcn.com/docs/cli) · [Official agent guidance](https://ui.shadcn.com/docs/skills)
