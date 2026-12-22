# Redesign without losing pages or copy

Start by identifying the canonical source and the role of each attachment. Original HTML, live routes and a proposed mock can disagree. Preserve the source the user named. Unless the mock is explicitly canonical use it as visual input only. Never overwrite source files for a design-only request. If a path is missing, state precisely which coverage or content remains unknown.

## One ledger for the whole job

Use a short working table. Track source path or URL, page title, distinct state, preserved content and destinations, target frame or route, observed viewport checks and unresolved gaps. Do not put private content in public docs.

1. Inspect the route definitions, page directories, header, footer, legal links, authentication, dynamic templates and important dialogs. Compare navigation with actual routes. Record external destinations separately. Work within authorized local data. Do not crawl unrelated sites or attempt to get around access limits.
2. Account for each page. Use representative records for dynamic templates and check short, long and empty cases. Include every explicitly requested instance. Keep unreachable pages and unknown states marked missing. A complete home frame alone cannot satisfy a site-wide request.
3. For locked content preserve wording, case, punctuation, CTAs, numbers, dates, repeated content, link destinations, labels, meaningful alt text and legal language. Preserve original brand assets. Reflow and regroup only where meaning and reading order survive. Flag dubious claims privately. Never invent testimonials, payouts, ratings, translations, extra CTAs or live data.
4. Resolve each page and its mobile composition. Record state variants for navigation, forms, empty or failure states as applicable. Verify one real transition from every navigation group. Check footer links, back navigation and dead ends.
5. Compare originals to deliverables. For Figma inspect native text nodes, components, prototype destinations and renders. For web work compare rendered states and optionally screen trusted HTML exports.

## Optional static screen

From a trusted toolkit run `python3 -I "$HOME/scopekit/kit.py" parity originals/ redesign/ --json`. Use two dedicated, non-sensitive folders with matching relative .html or .htm paths, or two explicit HTML files. Export hydrated states first if the originals are app shells. This opt-in command reads the supplied snapshots directly. Do not point it at a repository root or ignored private material.

It compares counts of normalized text blocks, link text with destinations, selected labels and form actions. A difference or empty text signals review. Paths may appear in results. Text, scripts and query values are never printed as change details. Block splitting or reordered inline markup can create false positives. Hidden text, changed order, image contents, script-driven navigation, state transitions and Figma layer fidelity need separate checks. Identical static snapshots cannot establish parity on their own.
