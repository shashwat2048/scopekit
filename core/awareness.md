## ScopeKit

When a change touches money, stock, balances, limited capacity or other shared state, do these before you finish, even if the request does not mention them. Skip them for other changes.

1. Find every function that writes the same data. Fix the same fault there too.
2. Assume two processes run the code at once. Use a conditional update and check the affected row count, a unique constraint, or a lock before the read (`SELECT ... FOR UPDATE`, SQLite `BEGIN IMMEDIATE`). Plain transactions are not enough.
3. Assume the same operation arrives again, including under a new ID.
4. Make each multi-step operation fail halfway and confirm that nothing is left behind.

Reproduce each one that applies with a short test. Say which ones you did not cover.

For more, run `python3 -I "$HOME/scopekit/kit.py"` from the project root with `skills backend-systems --ref risk`, `skills ss-fullstack`, `skills ui-review`, `find SYMBOL`, `deps FILE`, `tests FILE`, `changes` or `map`. Prefer the project's own tools and same-named skills.

Respect project rules and permissions. In reviews and questions, report these risks without editing.
