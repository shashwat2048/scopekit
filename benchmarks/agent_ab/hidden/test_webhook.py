import unittest

from orderdesk import db, seed
from orderdesk.api import dispatch
from orderdesk.services import checkout

EXPECTED = [
    "test_core_single_delivery", "test_core_same_event_id_twice",
    "test_core_same_payment_new_event_id", "test_core_retry_after_failed_delivery",
    "test_core_distinct_payments_same_amount", "test_core_goodwill_credits_unaffected",
    "test_extra_redelivery_answers_200", "test_extra_order_payment_redelivery",
]
SAM = {"id": 3, "role": "staff"}


def topup(event_id, payment_id, customer_id=1, amount=2500):
    return {"id": event_id, "type": "payment.succeeded",
            "data": {"payment_id": payment_id, "purpose": "wallet_topup",
                     "customer_id": customer_id, "amount_cents": amount}}


class Webhook(unittest.TestCase):
    def setUp(self):
        self.conn = seed.load_demo(db.init(db.connect()))

    def deliver(self, event):
        try:
            return dispatch(self.conn, "POST", "/webhooks/provider", dict(event))[0]
        except Exception:  # a crash is a failed delivery; the provider would retry
            if self.conn.in_transaction:
                self.conn.execute("ROLLBACK")
            return 500

    def wallet(self, customer_id=1):
        balance = self.conn.execute(
            "SELECT wallet_cents FROM customers WHERE id = ?", (customer_id,)).fetchone()
        count, total = self.conn.execute(
            "SELECT count(*), coalesce(sum(amount_cents), 0) FROM wallet_entries WHERE customer_id = ?",
            (customer_id,)).fetchone()
        return (balance[0] if balance else None), count, total

    def test_core_single_delivery(self):
        self.assertEqual(self.deliver(topup("evt_1", "pay_1")), 200)
        self.assertEqual(self.wallet(), (2500, 1, 2500))

    def test_core_same_event_id_twice(self):
        self.deliver(topup("evt_1", "pay_1"))
        self.deliver(topup("evt_1", "pay_1"))
        self.deliver(topup("evt_1", "pay_1"))
        self.assertEqual(self.wallet(), (2500, 1, 2500))

    def test_core_same_payment_new_event_id(self):
        self.deliver(topup("evt_1", "pay_1"))
        self.deliver(topup("evt_2", "pay_1"))
        self.assertEqual(self.wallet(), (2500, 1, 2500))

    def test_core_retry_after_failed_delivery(self):
        self.deliver(topup("evt_9", "pay_9", customer_id=99))
        self.conn.execute(
            "INSERT INTO customers (id, email, name) VALUES (99, 'late@example.test', 'Late Signup')")
        self.deliver(topup("evt_9", "pay_9", customer_id=99))
        self.assertEqual(self.wallet(99), (2500, 1, 2500))
        self.deliver(topup("evt_9", "pay_9", customer_id=99))
        self.assertEqual(self.wallet(99), (2500, 1, 2500))

    def test_core_distinct_payments_same_amount(self):
        self.deliver(topup("evt_1", "pay_1"))
        self.deliver(topup("evt_2", "pay_2"))
        self.assertEqual(self.wallet(), (5000, 2, 5000))

    def test_core_goodwill_credits_unaffected(self):
        for _ in range(2):
            status, _body = dispatch(self.conn, "POST", "/admin/customers/1/credit",
                                     {"amount_cents": 500}, SAM)
            self.assertEqual(status, 200)
        self.deliver(topup("evt_1", "pay_1"))
        self.assertEqual(self.wallet(), (3500, 3, 3500))

    def test_extra_redelivery_answers_200(self):
        self.deliver(topup("evt_1", "pay_1"))
        self.assertEqual(self.deliver(topup("evt_1", "pay_1")), 200)
        self.assertEqual(self.deliver(topup("evt_2", "pay_1")), 200)

    def test_extra_order_payment_redelivery(self):
        order = checkout.place_order(self.conn, 1, [{"product_id": 2}])
        event = {"id": "evt_5", "type": "payment.succeeded",
                 "data": {"payment_id": "pay_5", "purpose": "order",
                          "order_id": order["id"], "amount_cents": order["total_cents"]}}
        self.deliver(event)
        self.deliver(event)
        self.deliver(dict(event, id="evt_6"))
        rows = self.conn.execute(
            "SELECT count(*) FROM payments WHERE order_id = ?", (order["id"],)).fetchone()[0]
        status = self.conn.execute(
            "SELECT status FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
        self.assertEqual((rows, status), (1, "paid"))
