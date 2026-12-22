# Astryx · React application surfaces

Choose it when the project already uses it or an approved React application needs coordinated controls, layout and themes. A marketing page with a custom visual identity rarely needs a second design system. A design-only Figma task needs no npm change.

## Confirm the stack

Inspect the nearest manifest and lockfile for `@astryxdesign/core`, the chosen theme, React and react-dom. The reviewed release is beta and expects React 19+. Verify the installed versions. Do not upgrade a React 18 application just for a dialog. Inspect the app's base styles, existing provider, one neighboring component and any project-specific Astryx guidance.

## Build against the installed API

1. Where the matching trusted CLI is already available, inspect `astryx component Button` or the actual component you need. Read `astryx docs theme`, `astryx docs tokens` or `astryx template --list` only when needed. Verify props and composition from the installed types. No CLI available? Inspect existing imports and package declarations. Do not invent props from another component library.
2. Use the app's shell and content slots. Choose a matching form, settings or table pattern. Remove placeholder content and unused controls. Keep a product-specific hierarchy. Prefer tokens and supported component composition before custom CSS.
3. Check the chosen theme's fonts, reset, core stylesheet and theme overrides in the documented order. Use the matching Theme provider in the smallest appropriate client boundary. Confirm portalled menus inherit the intended appearance. With existing Tailwind, check the cascade layer ordering **before** its import, preflight ownership and color scheme. Avoid double resets. Use the installed version's integration example.
4. Do not run `astryx init` during discovery. It can change agent instruction files. Setup, codemods, swizzling and package changes require scope and a reviewed diff. Avoid mixing a second foundation into the same form.

**Verify** the production build, typography after fonts load, light and dark surfaces, first-render stability, portal contrast, keyboard dismissal and restored focus. For a mobile sheet check the affordance with the keyboard open. If the package is missing, keep working with local components or report the concrete compatibility decision.

[Project and requirements](https://github.com/meta/astryx) · [Component setup](https://github.com/meta/astryx/blob/main/packages/core/README.md)
