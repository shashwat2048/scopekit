## ScopeKit

When a change affects money, stock, balances, limited capacity, or the status of an order, booking or payment, do these before you finish, even if not asked. Skip them for other changes, including ordinary database, cache and library bugs.

1. Find every function that writes the same data. Fix the same fault there. Leave unrelated features alone.
2. Assume two processes run this at once. Use a conditional update and check the affected row count, a unique constraint, or a lock before the read (`SELECT ... FOR UPDATE`, SQLite `BEGIN IMMEDIATE`). Plain transactions are not enough.
3. Assume the same operation arrives again, including under a new ID.
4. Make each multi-step operation fail halfway and confirm nothing is left behind.

Reproduce only those that could happen here, with one short test each. Say which you did not cover.

For more, run `python3 -I "$HOME/scopekit/kit.py"` with `skills backend-systems --ref risk`, `find SYMBOL`, `tests FILE` or `changes`. Prefer the project's own tools and same-named skills.

Respect project rules and permissions. In reviews and questions, report these risks without editing.
