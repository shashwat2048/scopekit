def add_entry(conn, customer_id, amount_cents, reason, ref=None):
    cursor = conn.execute(
        "INSERT INTO wallet_entries (customer_id, amount_cents, reason, ref) VALUES (?, ?, ?, ?)",
        (customer_id, amount_cents, reason, ref),
    )
    return cursor.lastrowid


def entries(conn, customer_id):
    return conn.execute(
        "SELECT * FROM wallet_entries WHERE customer_id = ? ORDER BY id", (customer_id,)
    ).fetchall()
