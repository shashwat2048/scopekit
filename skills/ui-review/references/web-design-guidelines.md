# Web Design Guidelines · offline review

Default to findings only. Use only relevant sections of a trusted pinned ruleset if available. Never fetch or run remote rules automatically.

- Inspect landmarks, heading order, native semantics, accessible names, visible labels, input types and autocomplete. Check meaningful page titles, readable typography, wrapping and reserved space while loading.
- Follow the primary path by keyboard. Check order, visible unobscured focus, dialog containment, Escape and focus return. Interrupt transitions. Try reduced motion and narrow or zoomed views.
- Trigger invalid input and a denied response with synthetic data. Check error association, announcements, preserved fields, pending state, duplicate prevention and recovery. Verify the accessible name after state changes.

For each finding give file or element, viewport and state, observed impact, smallest fix and repeatable retest. Separate source inspection, browser observations and untested assumptions. A still cannot prove keyboard behavior.
