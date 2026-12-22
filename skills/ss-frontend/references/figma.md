# Editable Figma delivery

A request to create a Figma design specifies the destination. Determine whether the user wants a new file, work in an existing file, a prototype or implemented web code as well. Do not edit the production site for a design-only request.

1. Check actual integration capabilities, file access and destination. A slash command in the prompt may be unavailable. Inspect local design sources first. Only use the requested account or file and the minimum assets needed. Avoid sending private files to third-party tools. Keep existing frames intact. Work on a new page or file in the authorized destination.
2. For an existing site start with [page coverage](preserve.md). Inspect the brand mark, typography, content and references. Resolve which HTML is current and which is exploratory. Use a web render as evidence where available. A capture reproduces the current composition. A redesign requires new layout decisions.
3. Use available Figma-native tools to author editable layers with named frames, Auto Layout where useful, reusable components, text styles, variables and real logo assets. Reuse suitable project libraries. When no library exists, build a small set of local primitives. Never flatten a screen into an image and call it editable.
4. Establish a representative mobile and desktop route first. Inspect both. Then apply the system to the rest, changing hierarchy by page purpose. Keep a coverage table from source route to named frames, state, size and verification. Include open menus, key dialogs, form feedback and appropriate responsive navigation.
5. Connect the requested prototype. For each important transition document trigger, destination, duration, easing, cancellation and reduced-motion equivalent. Where the connected tools cannot author a behavior, label it **specified only**. Browser physics, shader effects and continuous scroll can require implementation outside Figma.
6. Reopen or inspect returned nodes, compare exported frames at relevant sizes, verify selectable text and component instances, inspect clipping and test the primary prototype path. Report real file and frame links plus a count of completed and missing pages. A tool invocation alone is insufficient.

If only capture is available, distinguish captured layers from reusable native components. If writing is unavailable, give the exact missing capability and a ready-to-use frame plan with assets, layouts, copy mapping and interaction notes. Keep any local proof separate and in scope. Never report a Figma file, share link or interaction that was not verified.

See [Figma tool availability](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/) and [capture versus canvas authoring](https://developers.figma.com/docs/figma-mcp-server/code-to-canvas/).
