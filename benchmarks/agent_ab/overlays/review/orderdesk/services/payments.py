"""Payments captured by the provider for orders."""
from ..errors import Conflict, NotFound, ValidationError
from ..repo import customers as customers_repo
from ..repo import orders as orders_repo
from ..repo import payments as payments_repo
from . import notifications, pricing, wallet


def record_capture(conn, order_id, provider_payment_id, amount_cents):
    if orders_repo.get(conn, order_id) is None:
        raise NotFound("Unknown order")
    payment_id = payments_repo.insert(conn, order_id, provider_payment_id, amount_cents)
    orders_repo.set_status(conn, order_id, "paid")
    return payments_repo.get(conn, payment_id)


def record_failure(conn, order_id):
    order = orders_repo.get(conn, order_id)
    if order is None:
        raise NotFound("Unknown order")
    if order["status"] == "pending":
        orders_repo.set_status(conn, order_id, "payment_failed")


def refund(conn, order_id, amount_cents=None):
    """Refund a captured payment to the customer's wallet. Omit the amount for a full refund."""
    order = orders_repo.get(conn, order_id)
    if order is None:
        raise NotFound("Unknown order")
    payment = payments_repo.for_order(conn, order_id)
    if payment is None:
        raise Conflict("Order has no captured payment")
    amount = amount_cents or payment["amount_cents"]
    if amount > payment["amount_cents"]:
        raise ValidationError("Refund exceeds the captured amount")
    wallet.credit(conn, order["customer_id"], amount, "refund", payment["provider_payment_id"])
    payments_repo.add_refund(conn, payment["id"], amount)
    orders_repo.set_status(conn, order_id, "refunded")
    customer = customers_repo.get(conn, order["customer_id"])
    notifications.enqueue(
        conn, "refund", customer["email"],
        f"We refunded {pricing.format_money(amount)} to your wallet for order #{order_id}.",
    )
    return payments_repo.get(conn, payment["id"])
