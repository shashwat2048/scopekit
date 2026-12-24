"""Seller withdrawals. A worker sends pending ones to the bank."""
from market.db import one


class NotEnoughMoney(Exception):
    pass


def withdraw(conn, seller_id, cents, request_id=None):
    """Move money from a seller's balance into a pending withdrawal and return its id."""
    balance = one(conn, "sellers", "id", seller_id)["balance_cents"]
    if cents > balance:
        raise NotEnoughMoney(seller_id)
    conn.execute("UPDATE sellers SET balance_cents = ? WHERE id = ?", (balance - cents, seller_id))
    return conn.execute("INSERT INTO withdrawals (seller_id, amount_cents, status, request_id) VALUES (?, ?, 'pending', ?)",
                        (seller_id, cents, request_id)).lastrowid


def cancel(conn, withdrawal_id):
    """Cancel a pending withdrawal and return the money."""
    row = one(conn, "withdrawals", "id", withdrawal_id)
    if row["status"] != "pending":
        return
    conn.execute("UPDATE withdrawals SET status = 'cancelled' WHERE id = ?", (withdrawal_id,))
    conn.execute("UPDATE sellers SET balance_cents = balance_cents + ? WHERE id = ?", (row["amount_cents"], row["seller_id"]))
