# Domain constraint

Keep this short note beside the owning package only when the rule is hard to infer. Replace the prompts with verified facts. Link existing team guidance instead of duplicating it. Omit secrets, raw requests and guesses.

- **Constraint** — What must remain true, even after a retry or partial failure? What surprising case would violate it?
- **Evidence** — Link the entry path and owning symbol, decision or schema that establishes the rule.
- **Authority** — Identify the source of truth, units, identity and allowed state transitions. If delivery can repeat, distinguish the operation ID from a delivery ID.
- **Writers** — List other handlers, workers, repairs or imports. Describe competing updates and recovery.
- **Regression** — Link one test and the assertion that protects this constraint. Give the focused command and working directory.
- **Freshness** — Record the last verified revision and the change that should trigger a recheck.
