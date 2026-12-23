from ..repo import wallet as wallet_repo
from ..services import auth, wallet
from . import serializers
from .router import route


@route("GET", r"/customers/(?P<customer_id>\d+)/wallet")
def get_wallet(request):
    customer_id = int(request.args["customer_id"])
    auth.require_owner_or_staff(request.actor, customer_id)
    return 200, serializers.wallet(
        customer_id,
        wallet.balance(request.conn, customer_id),
        wallet_repo.entries(request.conn, customer_id),
    )
