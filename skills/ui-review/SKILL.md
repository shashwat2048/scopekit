---
name: ui-review
description: Critique rendered UI for generic styling, hierarchy, accessibility, mobile layout, metadata and motion quality.
---

**Scope** — Critique rendered UI. Skip when reviewing prose or service code.

For named checks use [Web Design Guidelines](references/web-design-guidelines.md) or [Playwright CLI](references/playwright-cli.md). Honor the requested mode. For review only, leave files unchanged. For implementation, correct confirmed problems within scope and repeat the checks. Use the [designer checklist](../designer/craft.md) for relevant screens. Do not invoke the pstack prose editor for visual critique.

For a redesign compare source and result side by side at identical sizes. Verify all promised pages and locked content. For an editable design inspect the layer hierarchy and prototype links. For a screenshot alone report what is visible. Do not infer page completeness, motion or interaction from a still.

1. Inspect the actual rendered first viewport on phone and desktop, then the whole task. Name the visitor, main action and strongest evidence. If you cannot identify them in a few seconds, locate the competing element. Try replacing the brand name. Identify what still belongs unmistakably to this product.
2. Look for interchangeable filler, fake social proof, repetitive grids, oversized empty heroes, meaningless badges, decorative motion and visually identical priorities. Tie every recommendation to a specific user action. Preserve the parts that work.
3. On a promotional page check where the heading starts, whether the action fits a short laptop viewport, the empty space above the text, competing illustrations and edge crops. If available use `kit.py audit URL --hero --widths 1024 --height 585` to identify candidates for review. Inspect the image and copy together. Do not enforce one universal fold.
4. Run kit.py audit on the trusted local route when available. Use --public for public shareable pages and --motion scroll for scroll scenes. Inspect screenshots and live behavior separately. Exercise keyboard navigation, visible focus and return, long copy, 200% zoom, narrow layout, reduced motion, actual loading and error paths. Verify links and the primary action without real purchases or submissions. Test metadata in the initial HTML. Check the social image and crop.
5. Report the most consequential defects first. Give viewport and state, observed behavior, consequence, smallest fix and verification. Separate observed defects, design opinions and untested checks. Do not infer visual polish, accessibility compliance or smooth motion from a passing automated check.

**Done when** — Evidence by viewport, action and state, with a prioritized fix.
