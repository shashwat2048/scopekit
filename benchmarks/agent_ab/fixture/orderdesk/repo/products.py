def get(conn, product_id):
    return conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()


def insert(conn, sku, name, description, price_cents, active=1):
    cursor = conn.execute(
        "INSERT INTO products (sku, name, description, price_cents, active) VALUES (?, ?, ?, ?, ?)",
        (sku, name, description, price_cents, active),
    )
    return cursor.lastrowid


def search_name(conn, text, limit, offset):
    return conn.execute(
        "SELECT * FROM products WHERE active = 1 AND lower(name) LIKE '%' || lower(?) || '%' "
        "ORDER BY name LIMIT ? OFFSET ?",
        (text, limit, offset),
    ).fetchall()


def count_name(conn, text):
    return conn.execute(
        "SELECT count(*) FROM products WHERE active = 1 AND lower(name) LIKE '%' || lower(?) || '%'",
        (text,),
    ).fetchone()[0]
