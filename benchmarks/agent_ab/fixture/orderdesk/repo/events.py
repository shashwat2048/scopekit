def record(conn, event_id, kind, payload):
    conn.execute(
        "INSERT OR IGNORE INTO webhook_events (id, type, payload) VALUES (?, ?, ?)",
        (event_id, kind, payload),
    )


def get(conn, event_id):
    return conn.execute("SELECT * FROM webhook_events WHERE id = ?", (event_id,)).fetchone()
