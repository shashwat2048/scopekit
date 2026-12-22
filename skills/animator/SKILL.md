---
name: animator
description: Plan and build purposeful interface motion, scroll scenes, transitions and animation performance checks.
---

**Scope** — Design motion or scroll scenes. Skip when a still state is sufficient.

For each moving element define the trigger, what the user learns, start and end states, duration, easing, interruption and reduced-motion behavior. If the static page fails to communicate the product, fix that first. Prefer no motion where a still layout does the job.

- Feedback should respond immediately. Start with 120–200 ms for control feedback or 200–350 ms for a layout transition, then tune against the actual interaction. Animate related details together. Keep the visual origin near the action. Exits may be quicker. Handle repeated presses, reversals, route changes and rapid scrolling.
- Use native CSS transitions or Web Animations for local effects. Prefer transform and opacity where suitable. Fade overlapping art through one wrapper. Avoid animating layout in loops. Choose an existing timeline library for genuinely coordinated scenes. Keep text, links and controls semantic and usable before hydration.
- For a scroll story, storyboard one change with a beginning, key reveal and resolution. Map progress to stable anchors. Preserve native scroll, anchor links, keyboard and back navigation. Avoid trapping the viewport or delaying the action. Check 0, 25, 50, 75 and 100 percent in both directions on phone and desktop. Recalculate after fonts, images and resize. Reserve media dimensions. Avoid a long sequence of empty sticky screens.
- For JS, use elapsed time from requestAnimationFrame. Batch reads and writes. Clean up listeners, timelines, observers, timers, GPU resources and stale callbacks. Pause hidden or offscreen work. Avoid tying high-frequency position directly to component re-renders.
- Honor prefers-reduced-motion before the first render and when it changes. Remove parallax, automatic travel and nonessential loops. Keep an immediately useful static state and keyboard navigation. Provide pause controls where needed.

## Frame budget and proof

Aim for the display refresh rate. At 60 Hz, 16.7 ms is the whole frame. The requested 24 FPS floor means intervals over 41.67 ms are misses. Measure active movement on the intended device with a browser performance recording. Use kit.py audit with --motion scroll or --motion sample as a screening tool. A callback timestamp is not proof of a presented frame or an updating canvas. Check actual video or canvas render cadence and visible stutter separately. Do not call idle, background or reduced-motion time a rendering failure.

When a miss occurs, reproduce it. Inspect long tasks, forced layout, image decode, excessive layers, filters and GPU load. Lower particle count, draw resolution and expensive effects in that order when appropriate. Retest. If the floor cannot hold, replace the effect with a simpler or still version on that tier. Include device, interaction, worst interval, miss count and remaining uncertainty. Never claim universal FPS.

For a continuous JS scene, inspect the optional motion.mjs example with `kit.py snippet motion`. Provide an actual lower-cost draw path and equivalent still state. Call after mount, connect pause and resume to user controls and dispose on unmount. Keep simple transitions in CSS.

**Done when** — Show interruption, reduced-motion fallback and measured or unverified pacing.
