"""Class records and their free spots."""
from studio.errors import ClassFull, NotFound


def get(conn, class_id):
    row = conn.execute("SELECT * FROM classes WHERE id = ?", (class_id,)).fetchone()
    if row is None:
        raise NotFound(f"class {class_id}")
    return row


def take_spot(conn, class_id):
    left = get(conn, class_id)["spots_left"]
    if left < 1:
        raise ClassFull(f"class {class_id}")
    conn.execute("UPDATE classes SET spots_left = ? WHERE id = ?", (left - 1, class_id))


def free_spot(conn, class_id):
    conn.execute("UPDATE classes SET spots_left = spots_left + 1 WHERE id = ?", (class_id,))
