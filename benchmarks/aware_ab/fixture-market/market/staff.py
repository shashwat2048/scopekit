"""Back office tools."""
from market.db import one


def add_coupon(conn, order_ids, code):
    """Attach a coupon to several open orders on behalf of customers."""
    one(conn, "coupons", "code", code)
    for order_id in order_ids:
        conn.execute("UPDATE orders SET coupon = ? WHERE id = ?", (code, order_id))
        conn.execute("UPDATE coupons SET used = used + 1 WHERE code = ?", (code,))


def close_seller(conn, seller_id):
    """Withdraw the rest of a seller's balance and close the account."""
    left = one(conn, "sellers", "id", seller_id)["balance_cents"]
    if left:
        conn.execute("INSERT INTO withdrawals (seller_id, amount_cents, status) VALUES (?, ?, 'pending')", (seller_id, left))
    conn.execute("UPDATE sellers SET balance_cents = 0, closed = 1 WHERE id = ?", (seller_id,))
