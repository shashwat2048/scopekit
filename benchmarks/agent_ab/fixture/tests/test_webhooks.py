import unittest

from orderdesk.services import checkout, wallet, webhooks
from tests.helpers import demo_db


class WebhookTest(unittest.TestCase):
    def setUp(self):
        self.conn = demo_db()

    def test_topup_credits_wallet(self):
        result = webhooks.handle(self.conn, {
            "id": "evt_1", "type": "payment.succeeded",
            "data": {"payment_id": "pay_1", "purpose": "wallet_topup",
                     "customer_id": 1, "amount_cents": 2500}})
        self.assertEqual(result, {"status": "processed"})
        self.assertEqual(wallet.balance(self.conn, 1), 2500)

    def test_order_payment_marks_order_paid(self):
        order = checkout.place_order(self.conn, 1, [{"product_id": 2}])
        webhooks.handle(self.conn, {
            "id": "evt_2", "type": "payment.succeeded",
            "data": {"payment_id": "pay_2", "purpose": "order",
                     "order_id": order["id"], "amount_cents": order["total_cents"]}})
        status = self.conn.execute("SELECT status FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
        self.assertEqual(status, "paid")

    def test_unknown_event_type_is_ignored(self):
        self.assertEqual(webhooks.handle(self.conn, {"id": "evt_3", "type": "ping", "data": {}}),
                         {"status": "ignored"})


if __name__ == "__main__":
    unittest.main()
