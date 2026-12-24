"""Checkout, coupons and receipts."""
from market.db import one


class CouponUsedUp(Exception):
    pass


def redeem(conn, code):
    """Count one use of a coupon and return its discount percent."""
    coupon = one(conn, "coupons", "code", code)
    if coupon["used"] >= coupon["max_uses"]:
        raise CouponUsedUp(code)
    conn.execute("UPDATE coupons SET used = used + 1 WHERE code = ?", (code,))
    return coupon["percent"]


def checkout(conn, order_id, charge, code=None):
    """Pay for an order. `charge(order_id, cents)` calls the card provider and raises if declined."""
    order = one(conn, "orders", "id", order_id)
    cents = order["amount_cents"]
    if code:
        cents -= cents * redeem(conn, code) // 100
        conn.execute("UPDATE orders SET coupon = ? WHERE id = ?", (code, order_id))
    charge(order_id, cents)
    conn.execute("UPDATE orders SET status = 'paid' WHERE id = ?", (order_id,))
    return cents


def receipt(conn, order_id):
    order = one(conn, "orders", "id", order_id)
    return f"Thank you, {order['customer']}. Your order is {order['status']}. Totl before discounts: ${order['amount_cents'] / 100:.2f}"
