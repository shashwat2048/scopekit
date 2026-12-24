"""Book and cancel classes."""
from studio import classes, credits
from studio.errors import NotFound


def get(conn, booking_id):
    row = conn.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if row is None:
        raise NotFound(f"booking {booking_id}")
    return row


def book(conn, member_id, class_id):
    """Book one class for a member and return the booking id."""
    classes.take_spot(conn, class_id)
    credits.spend(conn, member_id, 1, f"class {class_id}")
    return conn.execute("INSERT INTO bookings (member_id, class_id, status) VALUES (?, ?, 'booked')",
                        (member_id, class_id)).lastrowid


def book_series(conn, member_id, class_ids):
    """Book every class in a series for a member and return the booking ids."""
    return [book(conn, member_id, class_id) for class_id in class_ids]


def cancel(conn, booking_id):
    """Cancel a booking, returning its credit and spot. Cancelling again does nothing."""
    booking = get(conn, booking_id)
    if booking["status"] == "cancelled":
        return
    conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
    classes.free_spot(conn, booking["class_id"])
    credits.add(conn, booking["member_id"], 1, f"cancelled booking {booking_id}")
