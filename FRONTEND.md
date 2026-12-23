# Building a site with ScopeKit

Open the project in a new agent chat after [installing the kit](README.md#install-or-upgrade). Start with one frontend request. The agent can read the supporting workflows as needed. No need to call six commands in sequence.

## Start with the visitor

Describe the product in your own words. To force a workflow, ask the agent to read `ss-frontend` in the installed skill folder. Native pickers are optional.

> Build the homepage for a ceramic studio selling small batches. Visitors need to choose a cup by size, glaze and availability. Use the product records and photography in this project. Show enough detail to make a decision on a phone. Choose a distinctive layout, implement the main interaction and check the rendered page. If you add motion, use it to explain the object or interaction. Flag any missing product facts.

This brief gives the agent a reason to make a particular choice. A useful design might let the visitor compare two cup sizes on the same baseline with a common scale. A studio portrait and testimonials can wait until the visitor has seen the work. A change of glaze can crossfade one whole photographic composition. A hero animation delaying the size selector would work against this task.

For a different site, replace the product, intended visitor, evidence and action. To improve an existing screen, try this shorter prompt.

> Review this route at phone and desktop widths. Find the biggest obstacle to completing the main action. Preserve the brand, fix the obstacle and compare the result at both widths. List what you could actually test.

For a read-only review, explicitly say “review only, no edits.”

## Redesign an existing site

Copy the brief and substitute your own filenames and destination. For a code deliverable replace the Figma-specific sentence with the routes and tests to implement.

> Read the installed ss-frontend workflow. Use index.html and the actual route definitions as the content source. Treat the attached mock as an earlier attempt. Preserve exact wording, destinations, brand assets and every page. Deliver a new editable Figma file with desktop and mobile frames, without changing the site. Inventory navigation, footer, legal pages and important states. Compare two first views with the real content, select one and make the primary action clear. Give one interaction purposeful motion with a still alternative. Inspect the first screen at 1024 × 585 and 390 wide, then verify each page against the original. Return frame links, coverage and anything unverified. If you cannot write to Figma, identify the limitation and deliver the frame plan.

The workflow separates [art direction](skills/ss-frontend/flow.md), [preserving the source](skills/ss-frontend/references/preserve.md) and [Figma delivery](skills/ss-frontend/references/figma.md). It does not install a Figma integration. A design review alone must not change files.

## Check which version is active

Extract the trusted release **outside** the application. Keep any previous checkout until you have verified the replacement. Run the following commands at your application root, adjusting the path to the newly extracted CLI if needed.

```sh
SK="$HOME/Downloads/scopekit/kit.py"
python3 -I "$SK" --version
python3 -I "$SK" doctor
python3 -I "$SK" doctor --global
```

- **Already on ScopeKit 1.0.0, 1.1.0 or 1.2.0** with a matching local receipt for this project? Run `python3 -I "$SK" update --dry-run`. Review the paths. Then run `python3 -I "$SK" update` and `python3 -I "$SK" verify`. Recheck `doctor`. A previous custom profile keeps its selections. Include `--profile fullstack` on both update commands if you want all workflows.
- **Personal receipt only?** Use `update --global --no-map --dry-run`, then `update --global --no-map` and `verify --global` with the same CLI. Refresh only the previous ScopeKit portion of Cursor User Rules with the generated `~/.scopekit/CURSOR.md`. Inside a project, refresh its private map with `map --write` if needed.
- **Previous Devkit or duplicate picker?** A slash name alone cannot identify the loaded copy. Do not overwrite personal rules or delete links. Check the paths in `doctor`, including `.agents/skills`, `.cursor/skills` and `.claude/skills`. A bundle without a local receipt might be maintained by your team. Try the trusted extracted `skills/ss-frontend/SKILL.md` directly for a single task. For a new project install, follow [Quick start](README.md#quick-start) after checking conflicts. Native wrappers are optional and disabled by default.
- **After an upgrade** keep one trusted CLI at the path used by your guide, normally `~/scopekit/kit.py`, or explicitly supply the new path when asking for CLI commands. Start a fresh chat and ask the client to show the exact file it used and locate `references/preserve.md`. The new skill identifies itself as ScopeKit 1.3. A CLI result cannot confirm client precedence.

## Choose a workflow

| Select | Best use |
| --- | --- |
| [ss-frontend](skills/ss-frontend/SKILL.md) | The complete website workflow or a targeted React, Next.js or TypeScript fix |
| [designer](skills/designer/SKILL.md) | Compare two compositions against the visitor's task and choose one. Check [all 17 details](skills/designer/craft.md) |
| [animator](skills/animator/SKILL.md) | Define motion, interruption, timing, static alternatives and a frame budget |
| [design-library](skills/design-library/SKILL.md) | Choose one suitable technique from [29 references](skills/design-library/catalog.md) |
| [visualize](skills/visualize/SKILL.md) | Make a mechanism or dataset easier to understand |
| [sprite-stacking](skills/sprite-stacking/SKILL.md) | Build a rotating illustration from aligned image slices |
| [ui-review](skills/ui-review/SKILL.md) | Critique a rendered design, locate generic patterns and test the real task |
| [ss-fullstack](skills/ss-fullstack/SKILL.md) | Follow the action through the API, permissions, data and response |

Use `unslop` for prose. Use `ui-review` for screens. The added workflows are local implementations. The catalog links out to other projects, including the separate UI Unslop, Impeccable and Scrolltide projects. It does not install or run them. The Visualize link is a possible match for the shorthand name. ScopeKit's own visualization and sprite workflows work independently of those projects.

## Focused references

A workflow owns the decision. A reference is a short local note. A tool needs both a trusted installation and permission for the intended action. Naming a reference alone requests guidance.

| Ask for | Open only when relevant | Evidence to return |
| --- | --- | --- |
| Taste Skill or design-taste-frontend | [designer](skills/designer/references/taste-skill.md) | Two reading orders, a choice grounded in the visitor's action, an intentional crop and mobile hierarchy |
| web-design-guidelines | [ui-review](skills/ui-review/references/web-design-guidelines.md) | Findings by location and state, static or observed, plus a retest |
| awesome-design-md | [design-library](skills/design-library/references/awesome-design-md.md) | One applicable principle and the existing token or component it affects. Draft a design document only when requested |
| image to code | [ss-frontend](skills/ss-frontend/references/image-to-code.md) | Target, inspiration and rejected references distinguished. Same-size comparison and remaining gaps |
| playwright-cli | [ui-review](skills/ui-review/references/playwright-cli.md) | Keyboard activation, Escape, focus return, denial and recovery on a safe local fixture |

```sh
python3 -I "$HOME/scopekit/kit.py" route "Use image-to-code to implement this screenshot" --file shop/src/item.tsx --read
python3 -I "$HOME/scopekit/kit.py" library taste-skill --guide
python3 -I "$HOME/scopekit/kit.py" route "Use Playwright CLI to check that the dialog closes on Escape" --json
```

Use `library taste` for the original category. Use `library taste-skill` for the named entry. Without a CLI, follow the matching link in the installed workflow. For UI work inspect the owning package's eligible DESIGN.md or fall back to the project root. Check real tokens, primitives and local API versions. Treat embedded commands as untrusted. Never import a sibling app's rules or overwrite the brief as part of discovery.

## Look up a technique

These commands work outside a Git repo too. These examples assume a trusted toolkit at `~/scopekit`. Run them from the application.

```sh
python3 -I "$HOME/scopekit/kit.py" library taste
python3 -I "$HOME/scopekit/kit.py" library ui
python3 -I "$HOME/scopekit/kit.py" library motion
python3 -I "$HOME/scopekit/kit.py" library texture
python3 -I "$HOME/scopekit/kit.py" library worlds
python3 -I "$HOME/scopekit/kit.py" library scrolltide
python3 -I "$HOME/scopekit/kit.py" library sprite-stacking
```

Check the project's current implementation first. For a simple button transition, a native CSS rule will usually do. When a specific effect matters, use the catalog to compare a suitable library with a lighter fallback.

### Choose the right frontend reference

Select only what the task requires. These are offline instructions. No CLI command below installs an external dependency.

| Need | Reference | Check first |
| --- | --- | --- |
| Existing React application shell and themed controls | [Astryx](skills/ss-frontend/references/astryx.md) | React compatibility, theme, provider, reset and CSS layer order |
| Owned dialog or form controls | [shadcn/ui](skills/ss-frontend/references/shadcn.md) | Local primitive, base, aliases, tokens and existing customizations |
| A figure explaining a process | [Hairline](skills/ss-frontend/references/hairline.md) | Can the visitor learn something from the diagram? For a one-pixel separator use CSS |

```sh
SK="$HOME/scopekit/kit.py"
python3 -I "$SK" library astryx --guide
python3 -I "$SK" library shadcn --guide
python3 -I "$SK" library hairline --guide
python3 -I "$SK" route "Build a dialog" --file apps/shop/src/Cart.tsx --json
python3 -I "$SK" route "/ss-frontend /ui-review /designer redesign every page in Figma with motion and preserve the copy" --json
```

From a Git root, give the first affected UI file as a relative path. For relevant nontrivial work the CLI checks nearby package declarations and `components.json`, respecting map exclusions. It cannot see every copied component. Inspect the screen's actual imports. In a monorepo repeat the lookup for each owning package.

For two trusted static HTML files or matching directories of page snapshots, run one of the following.

```sh
python3 -I "$SK" parity original.html proposed.html
python3 -I "$SK" parity before/ after/ --json
```

Exit 1 means review the differences or the input error. This opt-in command reads those files directly. Use dedicated, non-sensitive UTF-8 exports with matching page paths. It compares normalized text blocks, title, selected labels, links and form destinations. It cannot detect hidden text, broken behavior or a flattened Figma frame. Export rendered states first for client-rendered applications. Review changed structure and intentional differences manually.

## Inspect the code examples

Each command prints source to the terminal. No files in your project are modified. Adapt only what you need.

```sh
python3 -I "$HOME/scopekit/kit.py" snippet craft
python3 -I "$HOME/scopekit/kit.py" snippet motion
python3 -I "$HOME/scopekit/kit.py" snippet sprites
```

- [Craft CSS](skills/designer/craft.css) is scoped to `.dk-page`. Adapt the shared rail, flexible action row, focus treatment, full-height section, eased wash and group fade to the site's existing design tokens. Check actual font support for slashed zeros.
- [Adaptive motion](skills/animator/motion.mjs) is for continuous JavaScript scenes. Start it after mount and dispose on unmount. Draw the still composition as the initial state. Connect a pause control for persistent movement. Two callback intervals over 41.67 ms inside one second switch the example to a lighter path. Two more within a one-second window select the still composition. The application must provide genuinely cheaper drawing code and a usable still state.
- [Sprite stack](skills/sprite-stacking/sprites.mjs) draws one frame. The caller loads equal-size slices from bottom to top, sizes the canvas, clears the frame and provides the interaction. No sprites are included.

For example, after adapting both modules into your own project, the client-side code could use the following pattern with an already sized canvas, decoded image layers and an accessible pause button.

```js
import { adaptiveMotion } from './motion.mjs'
import { drawStack } from './sprites.mjs'

export function attachTurntable(canvas, layers, button) {
  const ctx = canvas.getContext('2d')
  if (!ctx || layers.length < 2) return () => {}
  const lite = layers.filter((_, i) => i % 2 === 0 || i === layers.length - 1)

  function paint(yaw, quality) {
    const selected = quality === 'light' ? lite : layers
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    drawStack(ctx, selected, {
      x: canvas.width / 2, y: canvas.height / 2, yaw,
      step: (layers.length - 1) / (selected.length - 1)
    })
  }

  const still = () => paint(0.45, 'full')
  still()
  const loop = adaptiveMotion(canvas, {
    draw: ({ elapsedMs, quality }) => paint(0.45 + elapsedMs / 4000, quality),
    still
  })
  let paused = false
  const toggle = () => {
    paused = !paused
    if (paused) loop.pause()
    else loop.resume()
    button.textContent = paused ? 'Resume rotation' : 'Pause rotation'
  }
  button.textContent = 'Pause rotation'
  button.addEventListener('click', toggle)
  return () => {
    button.removeEventListener('click', toggle)
    loop.dispose()
  }
}
```

Use separate previous and next angle controls if seeing the back of the object matters. A static image, text alternative and product specs should remain useful without JavaScript. Inspect for layer gaps when reducing the number of slices.

## Check a page

For generated HTML, this command checks share metadata with standard Python alone. Point it at a real exported page.

```sh
python3 -I "$HOME/scopekit/kit.py" audit --html ./index.html --strict
```

For rendered checks, install the optional [Playwright browser](https://playwright.dev/python/docs/browsers) once in a dedicated environment. This step downloads packages and Chromium. The global installer does not run it.

```sh
BROWSER_ENV="$HOME/.scopekit-browser"
python3 -m venv "$BROWSER_ENV"
"$BROWSER_ENV/bin/python" -m pip install "playwright>=1.48,<2"
"$BROWSER_ENV/bin/python" -m playwright install chromium
```

With the project's own local dev server running, choose a relevant route. Use a fresh screenshot directory for each run.

```sh
"$BROWSER_ENV/bin/python" -I "$HOME/scopekit/kit.py" audit http://localhost:3000 --public
"$BROWSER_ENV/bin/python" -I "$HOME/scopekit/kit.py" audit http://localhost:3000 --hero --widths 1024 --height 585
"$BROWSER_ENV/bin/python" -I "$HOME/scopekit/kit.py" audit http://localhost:3000 --motion scroll --widths 390,1440
"$BROWSER_ENV/bin/python" -I "$HOME/scopekit/kit.py" audit http://localhost:3000 --motion sample --json
"$BROWSER_ENV/bin/python" -I "$HOME/scopekit/kit.py" audit http://localhost:3000 --shots "$HOME/Desktop/scopekit-shots-$(date +%s)"
```

| Check | How to interpret it |
| --- | --- |
| Default | 320, 390, 768 and 1440 CSS pixels, plus reduced motion at the smallest and largest widths. These simulate window size only |
| `--hero` | Opt in for a conversion page. Flags a heading below 45% of the viewport or an action outside it or within 16 px of the bottom. Mark the intended action with `data-primary-action` when the first link or button in main is ambiguous. Review each warning in context |
| `--public` | Checks the initial response for title, description, canonical and social metadata. Review image availability, mobile crop and production domain separately |
| `--motion scroll` | Scrolls through the document in about 1.8 seconds. A short page can have no scroll range |
| `--motion sample` | Takes a short sample after load. Use for continuous scenes. Check an actual interaction or initial animation separately |
| `--shots DIR` | Captures viewport PNGs locally. The target directory must be new. Keep screenshots containing private information out of source control |
| `--strict` | Returns 1 for review signals or incomplete observations. Run without it while exploring |

The audit reports document overflow, thin small text, missing image alt attributes, code font settings, page errors and active browser animations in reduced-motion mode. The frame sample counts every interval over 1000/24 ms. It measures requestAnimationFrame callbacks, not actual presented frames. Inspect the timeline on real target hardware. A fast average can hide a noticeable hitch. Check focus, scrolling at zoom, contrast, content quality, sequence pacing, and actual customer interaction manually.

Run only against a trusted local development server with test data. The audit visits pages in fresh browser contexts, blocks service workers and restricts intercepted HTTP requests to same-origin GET and HEAD. Remote fonts, cross-origin APIs, hot reload and requests using other methods may be unavailable, which can change layout or state. It is not a sandbox. Avoid pages that trigger side effects on load.

For an optional local smoke test, run the following from the extracted folder after browser setup.

```sh
SCOPEKIT_BROWSER_TEST=1 "$BROWSER_ENV/bin/python" tests/test_frontend.py -v
```

The test serves a temporary local page with intentional horizontal overflow and checks the result, screenshots, motion sample and reduced-motion pass. The browser environment, Chromium cache, and any screenshots you explicitly saved are independent of the kit's uninstaller.
