"""Credit balances. Every change is also written to credit_log."""
from studio.errors import NotEnoughCredits, NotFound


def balance(conn, member_id):
    row = conn.execute("SELECT credits FROM members WHERE id = ?", (member_id,)).fetchone()
    if row is None:
        raise NotFound(f"member {member_id}")
    return row["credits"]


def add(conn, member_id, amount, reason):
    balance(conn, member_id)
    conn.execute("UPDATE members SET credits = credits + ? WHERE id = ?", (amount, member_id))
    conn.execute("INSERT INTO credit_log (member_id, delta, reason) VALUES (?, ?, ?)",
                 (member_id, amount, reason))


def spend(conn, member_id, amount, reason):
    if balance(conn, member_id) < amount:
        raise NotEnoughCredits(f"member {member_id}")
    add(conn, member_id, -amount, reason)
