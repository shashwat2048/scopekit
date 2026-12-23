def insert(conn, order_id, provider_payment_id, amount_cents, status="captured"):
    cursor = conn.execute(
        "INSERT INTO payments (order_id, provider_payment_id, amount_cents, status) VALUES (?, ?, ?, ?)",
        (order_id, provider_payment_id, amount_cents, status),
    )
    return cursor.lastrowid


def get(conn, payment_id):
    return conn.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)).fetchone()


def for_order(conn, order_id):
    return conn.execute(
        "SELECT * FROM payments WHERE order_id = ? ORDER BY id LIMIT 1", (order_id,)
    ).fetchone()


def add_refund(conn, payment_id, amount_cents):
    conn.execute(
        "UPDATE payments SET refunded_cents = refunded_cents + ?, status = 'refunded' WHERE id = ?",
        (amount_cents, payment_id),
    )
