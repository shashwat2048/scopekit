Start with existing package guidance. Propose a compact AGENTS.md change only for a verified gap. Show the proposed text or minimal diff for review. Do not write files or install packages. Preserve existing instructions and any team policy. Skip anything you cannot verify. Never read secrets.

Use scoped inspection of manifests, scripts, CI, existing guidance, one feature path and neighboring tests. Include only useful items.

- Where commands run, runtime version, package manager and exact existing dev, focused test, lint, typecheck and build commands where defined. Label commands inferred from scripts as untested.
- Frontend entry points, router, shared UI and tokens, data client, caching, forms, generated types and browser test setup where applicable.
- Backend request path, service boundaries, persistence, workers, migrations and critical invariants where applicable.
- One example path from entry point to implementation to test. Link deeper docs and navigation helpers by relative path with a short trigger for when to use them.

Keep shared personal preferences and long checklists out. If the existing file is sufficient, say so. Flag any conflicting tool-specific instructions or duplicate always-on rules separately. If the repo has CLAUDE.md, check whether it imports @AGENTS.md. Avoid creating a circular import.

Use local repo-specific docs for commands, architecture and domain constraints. If an unusual invariant is hard to infer, propose a note beside its owner. Cite the path and symbol, source of truth, transitions, other writers, failure mode, one regression assertion and command, last verified revision and invalidation trigger. Leave unverified rules out. Never auto-import notes. Record a durable choice using the decision template only if useful. Keep all output proposed until the owner requests file edits.
