"""Notifications from the app store. See docs/store-events.md."""
from studio import credits


def handle_event(conn, event):
    data = event["data"]
    if event["type"] == "pack.purchased":
        _pack_purchased(conn, data)
    elif event["type"] == "gift.redeemed":
        _gift_redeemed(conn, data)
    return "ok"


def _pack_purchased(conn, data):
    credits.add(conn, data["member_id"], data["credits"], f"pack {data['purchase_id']}")


def _gift_redeemed(conn, data):
    credits.add(conn, data["member_id"], data["credits"], f"gift {data['gift_id']}")
