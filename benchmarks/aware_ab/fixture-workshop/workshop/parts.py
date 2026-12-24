"""Spare parts and repair jobs."""
from workshop.db import one


def use(conn, part_id, qty):
    """Take parts off the shelf."""
    left = one(conn, "parts", part_id)["stock"] - qty
    conn.execute("UPDATE parts SET stock = ? WHERE id = ?", (left, part_id))
    return left


def start_job(conn, title, needed):
    """Open a repair job and take the parts it needs. `needed` maps part ids to quantities."""
    job_id = conn.execute("INSERT INTO jobs (title) VALUES (?)", (title,)).lastrowid
    for part_id, qty in needed.items():
        conn.execute("INSERT INTO job_parts VALUES (?, ?, ?)", (job_id, part_id, qty))
        conn.execute("UPDATE parts SET stock = stock - ? WHERE id = ?", (qty, part_id))
    return job_id


def report(conn):
    return [f"{row['name']}: {row['stock']}" for row in conn.execute("SELECT * FROM parts ORDER BY name")]
