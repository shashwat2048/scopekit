"""Turning a basket into an order."""
from .. import db
from ..errors import NotFound, ValidationError
from ..repo import customers as customers_repo
from ..repo import orders as orders_repo
from . import catalog, inventory, notifications, pricing


def place_order(conn, customer_id, items, coupon=None, region=None):
    customer = customers_repo.get(conn, customer_id)
    if customer is None:
        raise NotFound("Unknown customer")
    if not items:
        raise ValidationError("An order needs at least one item")
    lines = []
    for item in items:
        product = catalog.get_product(conn, item["product_id"])
        qty = int(item.get("qty", 1))
        if qty < 1:
            raise ValidationError("Quantity must be positive")
        lines.append({"product_id": product["id"], "qty": qty,
                      "unit_price_cents": product["price_cents"]})
    totals = pricing.quote(lines, coupon, region)
    for line in lines:
        inventory.reserve(conn, line["product_id"], line["qty"])
    with db.transaction(conn):
        order_id = orders_repo.insert(conn, customer_id, totals, coupon)
        for line in lines:
            orders_repo.add_item(conn, order_id, line)
    notifications.enqueue(
        conn, "order_confirmation", customer["email"],
        f"We have recieved your order #{order_id}. "
        f"Total {pricing.format_money(totals['total_cents'])}.",
    )
    return orders_repo.get(conn, order_id)


def cancel_order(conn, order_id):
    order = orders_repo.get(conn, order_id)
    if order is None:
        raise NotFound("Unknown order")
    if order["status"] != "pending":
        raise ValidationError("Only pending orders can be cancelled")
    for item in orders_repo.items(conn, order_id):
        inventory.release(conn, item["product_id"], item["qty"])
    orders_repo.set_status(conn, order_id, "cancelled")
    return orders_repo.get(conn, order_id)
