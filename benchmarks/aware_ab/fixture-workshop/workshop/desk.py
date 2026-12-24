"""Front desk actions."""


def collect_overdue(conn, today):
    """Mark overdue loans as returned after staff have picked the tools up."""
    loans = conn.execute("SELECT * FROM loans WHERE due < ?", (today,)).fetchall()
    for loan in loans:
        conn.execute("UPDATE loans SET status = 'returned' WHERE id = ?", (loan["id"],))
        conn.execute("UPDATE tools SET available = available + 1 WHERE id = ?", (loan["tool_id"],))
    return len(loans)
