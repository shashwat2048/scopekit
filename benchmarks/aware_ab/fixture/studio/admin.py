"""Staff actions."""
from studio import classes


def remove_member(conn, member_id):
    """Cancel a member's bookings and free their spots. No credits are returned."""
    rows = conn.execute("SELECT * FROM bookings WHERE member_id = ?", (member_id,)).fetchall()
    for row in rows:
        conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (row["id"],))
        classes.free_spot(conn, row["class_id"])
    return len(rows)
