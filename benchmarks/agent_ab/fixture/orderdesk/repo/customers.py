def get(conn, customer_id):
    return conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()


def insert(conn, email, name, role="customer", customer_id=None):
    cursor = conn.execute(
        "INSERT INTO customers (id, email, name, role) VALUES (?, ?, ?, ?)",
        (customer_id, email, name, role),
    )
    return cursor.lastrowid


def adjust_wallet(conn, customer_id, delta_cents):
    conn.execute(
        "UPDATE customers SET wallet_cents = wallet_cents + ? WHERE id = ?",
        (delta_cents, customer_id),
    )
