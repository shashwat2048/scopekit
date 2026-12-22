---
name: sprite-stacking
description: Build an interactive layered pixel illustration or a rotating sprite from original or supplied artwork.
---

**Scope** — Build a layered sprite turntable. Skip when a true 3D model is necessary.

Use this for a purposeful product cutaway, pixel-art scene or small turntable. Define the silhouette, pivot, layer spacing, palette, scale and light direction first. Use original or authorized source material. If only views are supplied, infer a coherent volume and flag uncertain geometry. Never describe an inferred layer as a measured cross-section.

Construct aligned horizontal slices with a common origin and transparent background. Store the slice order and anchor as data. Draw the bottom first. Rotate every slice around the same pivot and translate the screen position upward by its height times the layer step. Keep lighting consistent. Compare front, side and rear silhouettes and check diagonal angles for holes and wobble. For a real camera crossing under the object, sort by depth or use geometry.

Use a bounded canvas with smoothing disabled for crisp pixel art, cached slices and a controlled device-pixel ratio. Drive motion by elapsed time. Pause when hidden, offscreen or reduced motion is requested. Give pointer drag an equivalent keyboard interaction and a static view with accessible text. Profile the moving result using the animator budget. Keep page controls outside the decorative layer. Verify a full turn, resize, touch input and cleanup.

See `kit.py snippet sprites` for a canvas renderer with a shared pivot, orthographic projection and state cleanup. Pass already decoded slices from bottom to top. Use elevation above zero for a readable top surface. Keep step near one logical pixel to avoid gaps. The function draws a single frame. A static view does not require a loop.

**Done when** — Verify silhouette, pivot, pause and cleanup.
