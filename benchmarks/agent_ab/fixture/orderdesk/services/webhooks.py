"""Payment-provider webhooks. Delivery rules are in docs/webhooks.md."""
import json

from ..repo import events as events_repo
from . import payments, wallet


def handle(conn, event):
    kind = event.get("type")
    handler = HANDLERS.get(kind)
    if handler is None:
        return {"status": "ignored"}
    events_repo.record(conn, event["id"], kind, json.dumps(event, sort_keys=True))
    handler(conn, event["data"])
    return {"status": "processed"}


def _payment_succeeded(conn, data):
    if data.get("purpose") == "wallet_topup":
        wallet.credit(conn, data["customer_id"], data["amount_cents"], "topup", data["payment_id"])
    else:
        payments.record_capture(conn, data["order_id"], data["payment_id"], data["amount_cents"])


def _payment_failed(conn, data):
    if data.get("purpose") != "wallet_topup":
        payments.record_failure(conn, data["order_id"])


HANDLERS = {
    "payment.succeeded": _payment_succeeded,
    "payment.failed": _payment_failed,
}
