from ..errors import ValidationError
from ..repo import inventory as inventory_repo
from ..services import auth, catalog, reports, wallet
from .router import route


@route("POST", r"/admin/customers/(?P<customer_id>\d+)/credit")
def goodwill_credit(request):
    """Staff can add store credit by hand, for example after a complaint."""
    auth.require_staff(request.actor)
    amount = request.body.get("amount_cents")
    if not isinstance(amount, int):
        raise ValidationError("amount_cents must be an integer")
    balance = wallet.credit(request.conn, int(request.args["customer_id"]), amount, "goodwill")
    return 200, {"balance_cents": balance}


@route("POST", r"/admin/products/(?P<product_id>\d+)/restock")
def restock(request):
    auth.require_staff(request.actor)
    available = request.body.get("available")
    if not isinstance(available, int) or available < 0:
        raise ValidationError("available must be a non-negative integer")
    product = catalog.get_product(request.conn, int(request.args["product_id"]))
    inventory_repo.set_available(request.conn, product["id"], available)
    return 200, {"product_id": product["id"], "available": available}


@route("GET", r"/admin/reports/daily")
def daily_report(request):
    auth.require_staff(request.actor)
    return 200, reports.daily_summary(request.conn)
