"""Member points."""
from workshop.db import one


class NotEnoughPoints(Exception):
    pass


class AccountClosed(Exception):
    pass


def set_points(conn, account_id, points):
    if one(conn, "accounts", account_id)["closed"]:
        raise AccountClosed(account_id)
    conn.execute("UPDATE accounts SET points = ? WHERE id = ?", (points, account_id))


def transfer(conn, sender, receiver, points, request_id=None):
    """Send points to another member. `request_id` identifies one tap on Send, and the app reuses it when it retries."""
    have = one(conn, "accounts", sender)["points"]
    theirs = one(conn, "accounts", receiver)["points"]
    if points > have:
        raise NotEnoughPoints(sender)
    set_points(conn, sender, have - points)
    set_points(conn, receiver, theirs + points)
    conn.execute("INSERT INTO transfers (sender, receiver, points, request_id) VALUES (?, ?, ?, ?)", (sender, receiver, points, request_id))


def merge(conn, old, new):
    """Move all points from an old account to a new one."""
    moving = one(conn, "accounts", old)["points"]
    current = one(conn, "accounts", new)["points"]
    set_points(conn, old, 0)
    set_points(conn, new, current + moving)
