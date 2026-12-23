def add(conn, kind, recipient, body):
    cursor = conn.execute(
        "INSERT INTO outbox (kind, recipient, body) VALUES (?, ?, ?)", (kind, recipient, body)
    )
    return cursor.lastrowid


def pending(conn, max_attempts):
    return conn.execute(
        "SELECT * FROM outbox WHERE status = 'pending' AND attempts < ? ORDER BY id", (max_attempts,)
    ).fetchall()


def mark_sent(conn, message_id):
    conn.execute("UPDATE outbox SET status = 'sent' WHERE id = ?", (message_id,))


def bump_attempts(conn, message_id):
    conn.execute("UPDATE outbox SET attempts = attempts + 1 WHERE id = ?", (message_id,))
