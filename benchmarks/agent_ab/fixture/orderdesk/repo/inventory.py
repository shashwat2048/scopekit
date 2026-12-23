def get_available(conn, product_id):
    row = conn.execute(
        "SELECT available FROM inventory WHERE product_id = ?", (product_id,)
    ).fetchone()
    return None if row is None else row["available"]


def set_available(conn, product_id, available):
    conn.execute(
        "INSERT INTO inventory (product_id, available) VALUES (?, ?) "
        "ON CONFLICT(product_id) DO UPDATE SET available = excluded.available",
        (product_id, available),
    )
