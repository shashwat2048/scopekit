from ..errors import NotFound
from ..repo import orders as orders_repo
from ..services import auth, checkout, payments
from . import serializers
from .router import route


@route("POST", r"/orders")
def create_order(request):
    actor = auth.require(request.actor)
    order = checkout.place_order(
        request.conn,
        actor["id"],
        request.body.get("items", []),
        request.body.get("coupon"),
        request.body.get("region"),
    )
    return 201, serializers.order(order, orders_repo.items(request.conn, order["id"]))


@route("GET", r"/orders/(?P<order_id>\d+)")
def get_order(request):
    auth.require(request.actor)
    order = _load(request)
    auth.require_owner_or_staff(request.actor, order["customer_id"])
    return 200, serializers.order(order, orders_repo.items(request.conn, order["id"]))


@route("POST", r"/orders/(?P<order_id>\d+)/cancel")
def cancel_order(request):
    auth.require(request.actor)
    order = _load(request)
    auth.require_owner_or_staff(request.actor, order["customer_id"])
    order = checkout.cancel_order(request.conn, order["id"])
    return 200, serializers.order(order, orders_repo.items(request.conn, order["id"]))


@route("POST", r"/orders/(?P<order_id>\d+)/refund")
def refund_order(request):
    auth.require(request.actor)
    order = _load(request)
    payment = payments.refund(request.conn, order["id"], request.body.get("amount_cents"))
    return 200, serializers.payment(payment)


def _load(request):
    order = orders_repo.get(request.conn, int(request.args["order_id"]))
    if order is None:
        raise NotFound("Unknown order")
    return order
