def insert(conn, customer_id, totals, coupon=None):
    cursor = conn.execute(
        "INSERT INTO orders (customer_id, subtotal_cents, discount_cents, tax_cents, total_cents, coupon) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (customer_id, totals["subtotal_cents"], totals["discount_cents"],
         totals["tax_cents"], totals["total_cents"], coupon),
    )
    return cursor.lastrowid


def add_item(conn, order_id, line):
    conn.execute(
        "INSERT INTO order_items (order_id, product_id, qty, unit_price_cents) VALUES (?, ?, ?, ?)",
        (order_id, line["product_id"], line["qty"], line["unit_price_cents"]),
    )


def get(conn, order_id):
    return conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()


def items(conn, order_id):
    return conn.execute(
        "SELECT product_id, qty, unit_price_cents FROM order_items WHERE order_id = ? ORDER BY rowid",
        (order_id,),
    ).fetchall()


def set_status(conn, order_id, status):
    conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))


def totals_by_status(conn):
    return conn.execute(
        "SELECT status, count(*) AS orders, coalesce(sum(total_cents), 0) AS total_cents "
        "FROM orders GROUP BY status ORDER BY status"
    ).fetchall()
