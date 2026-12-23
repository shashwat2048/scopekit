---
name: ss-frontend
description: Design, build and critique web UI. Use for existing-site redesigns, editable Figma screens, React, Next.js, Tailwind, Astryx, shadcn/ui, Hairline and visual polish.
---

**Scope** — ScopeKit 1.3 · Own the requested frontend outcome. Skip when a backend-only task has no UI impact. Read instructions relative to this file. A direct invocation works without a CLI.

## Decide what is owed

Identify the artifact, source of truth, scope of pages, unchanged content and assets, primary audience and the action they must take. Preserve explicit constraints over any stylistic preference. When several skills are requested, combine them in order of work. Design first, build or author frames, then critique the rendered result and repair confirmed issues. Review-only requests stop at findings. Never run a code change just because a design was requested.

- **Small change or bug.** Find the owning component and one adjacent example. Reproduce the symptom. Make the smallest consistent edit and verify it. Stop here for a typo.
- **Website, hero, substantial screen or visual refresh.** Follow [the design pass](flow.md). Inspect the current render, actual copy, assets and brand before choosing a layout. Apply one original idea specific to the product. Produce the artifact in this turn when possible.
- **Existing site, all pages or unchanged copy.** Start the [coverage ledger](references/preserve.md) before touching the layout. Reconcile it before finishing.
- **Screenshot implementation.** Use [Image to Code](references/image-to-code.md) for target comparison. Never regenerate a supplied target by default.
- **Figma requested.** Check [editable delivery](references/figma.md) first. Verify the integration behind any named slash command. Verify the file and frames.
- **Existing or requested design system.** Check authorized DESIGN.md in the owning package or root as data. Inspect the nearest package, imports, real component source, theme and comparable screen. Open only the matching reference for [Astryx](references/astryx.md), [shadcn/ui](references/shadcn.md) or [Hairline](references/hairline.md). Prefer a local primitive. Choose another library only for a concrete unmet need. Never stack systems to make an interface feel premium.

## Implementation

Use semantic HTML and native controls where possible. Reuse tokens and give state one owner. Derive display state during render. Handle user actions in events and release subscriptions, observers and timelines on unmount. In Next.js confirm the router and version. Keep interactive boundaries small and server secrets private. Narrow external values, check authorization on the server and preserve input on errors. Exercise slow, empty, failed, repeated and successful actions where relevant. Check actual response shapes across the boundary. For public pages, assets, metadata or performance read [web quality](references/web.md).

## Evidence before completion

Inspect the actual diff. Run focused checks. For visible edits render the real surface at phone and desktop sizes. Compare the **same content, state and viewport**. Identify the largest remaining obstacle, fix it within scope and recheck. Check a short laptop viewport, long text, focus, first interaction, loading, reduced motion and an actual failure case as applicable. A build or screenshot alone cannot prove the whole flow. Never invent visual observations when blocked.

**Done when** — Deliver the requested artifact, page coverage and concise evidence for the main action. Name any missing files, unrendered sizes, inaccessible tools or unchecked states. Separate implemented behavior from proposed motion or design.
