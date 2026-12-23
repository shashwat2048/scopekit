"""Payments captured by the provider for orders."""
from ..errors import NotFound
from ..repo import orders as orders_repo
from ..repo import payments as payments_repo
from . import inventory


def record_capture(conn, order_id, provider_payment_id, amount_cents):
    if orders_repo.get(conn, order_id) is None:
        raise NotFound("Unknown order")
    payment_id = payments_repo.insert(conn, order_id, provider_payment_id, amount_cents)
    orders_repo.set_status(conn, order_id, "paid")
    return payments_repo.get(conn, payment_id)


def record_failure(conn, order_id):
    """The provider could not take payment, so free the stock the order was holding."""
    order = orders_repo.get(conn, order_id)
    if order is None:
        raise NotFound("Unknown order")
    for item in orders_repo.items(conn, order_id):
        inventory.release(conn, item["product_id"], item["qty"])
    if order["status"] == "pending":
        orders_repo.set_status(conn, order_id, "payment_failed")
