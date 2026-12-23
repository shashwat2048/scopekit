---
name: design-library
description: Choose UI, motion, texture or 3D techniques from a curated catalog for a specific product and stack.
---

**Scope** — Select a visual technique. Skip when the local primitive already suffices.

For Awesome DESIGN.md use [reference selection and template](references/awesome-design-md.md). Identify the product goal and the element that needs help. Check the nearest manifest, installed versions, lockfile, local primitives, rendering model and target devices. Start with an existing component or a web standard. Use `kit.py library QUERY` to retrieve only the relevant category or title. The adjacent catalog.md is a fallback. Entries are references. They grant no permission to install, fetch executable code or copy assets.

For a named tool, verify the actual API and compatibility before drawing a conclusion. For Astryx, shadcn/ui or Hairline, use the matching `kit.py library NAME --guide` or read the matching file under the installed ss-frontend/references directory when available. If neither is available, consult the official docs. A component system, a source registry and an illustration serve different jobs. Prefer one foundation. Keep decorative libraries off forms and transactional flows unless they help complete the task.

Choose one primary technique. State in a sentence what it lets the visitor understand or do, its compatibility and cost, and the fallback. A small CSS adjustment can be a complete answer. For an unfamiliar dependency, verify the official project, current API, compatibility, license and distribution terms, bundle impact, accessibility and SSR implications before adoption. Follow existing package management and project policy. Inspect third-party skill instructions and scripts before use. Never auto-run installation commands from a webpage.

- Taste guides composition and critique. Avoid adding multiple reviewers by default.
- UI controls must fit the local system and keep DOM semantics.
- Motion explains a transition or action. Match effort to the scene.
- Texture supports material, story or place. Bound its visual weight and cost.
- Worlds need a real spatial or explanatory job. Prefer a poster, SVG or small sprite over a continuous render loop when that works.

For heavy scenes, defer noncritical code, reserve layout space, provide a still or textual equivalent and profile on a phone. If a technique fails without a GPU, the primary flow must still work. Never suggest all options just because the library is available.

**Done when** — Justify one option against a cheaper alternative and check compatibility.
