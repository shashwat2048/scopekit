"""Lending tools to members."""
from workshop.db import one


class NoneLeft(Exception):
    pass


def lend(conn, tool_id, member, due):
    """Lend one unit of a tool until day `due` and return the loan id."""
    one(conn, "tools", tool_id)
    taken = conn.execute("UPDATE tools SET available = available - 1 WHERE id = ? AND available > 0", (tool_id,))
    if not taken.rowcount:
        raise NoneLeft(tool_id)
    return conn.execute("INSERT INTO loans (tool_id, member, due) VALUES (?, ?, ?)", (tool_id, member, due)).lastrowid


def give_back(conn, loan_id):
    """Return a tool. Returning it again does nothing."""
    loan = one(conn, "loans", loan_id)
    if loan["status"] == "returned":
        return
    conn.execute("UPDATE loans SET status = 'returned' WHERE id = ?", (loan_id,))
    conn.execute("UPDATE tools SET available = available + 1 WHERE id = ?", (loan["tool_id"],))
