import unittest

from orderdesk.repo import inventory as inventory_repo
from orderdesk.services import checkout, webhooks
from tests.helpers import demo_db


class PaymentFailureTest(unittest.TestCase):
    def test_failed_payment_frees_the_reserved_stock(self):
        conn = demo_db()
        order = checkout.place_order(conn, 1, [{"product_id": 1, "qty": 2}])
        self.assertEqual(inventory_repo.get_available(conn, 1), 3)
        webhooks.handle(conn, {
            "id": "evt_1", "type": "payment.failed",
            "data": {"payment_id": "pay_1", "purpose": "order", "order_id": order["id"]}})
        self.assertEqual(inventory_repo.get_available(conn, 1), 5)
        status = conn.execute("SELECT status FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
        self.assertEqual(status, "payment_failed")


if __name__ == "__main__":
    unittest.main()
