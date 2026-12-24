## Before you finish a fix

When a change touches money, stock, balances, limited capacity or other shared state, do these before you finish, even if the request does not mention them.

1. Find every function that writes the same data. Fix the same fault there too.
2. Assume two processes run the code at once. Read and write inside one write transaction, or use a conditional update and check the affected row count.
3. Assume the same operation arrives again, including under a new ID.
4. Make each multi-step operation fail halfway and confirm that nothing is left behind.

Reproduce each one that applies with a short test. Say which ones you did not cover.
