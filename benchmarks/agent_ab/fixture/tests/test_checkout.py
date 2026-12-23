import unittest

from orderdesk.errors import OutOfStock
from orderdesk.repo import inventory as inventory_repo
from orderdesk.services import checkout
from tests.helpers import demo_db


class CheckoutTest(unittest.TestCase):
    def setUp(self):
        self.conn = demo_db()

    def test_place_order_reserves_stock_and_queues_confirmation(self):
        order = checkout.place_order(self.conn, 1, [{"product_id": 1, "qty": 2}])
        self.assertEqual(order["status"], "pending")
        self.assertEqual(order["total_cents"], 5148)
        self.assertEqual(inventory_repo.get_available(self.conn, 1), 3)
        kinds = [row["kind"] for row in self.conn.execute("SELECT kind FROM outbox")]
        self.assertEqual(kinds, ["order_confirmation"])

    def test_out_of_stock(self):
        with self.assertRaises(OutOfStock):
            checkout.place_order(self.conn, 1, [{"product_id": 5}])

    def test_cancel_releases_stock(self):
        order = checkout.place_order(self.conn, 1, [{"product_id": 3}])
        checkout.cancel_order(self.conn, order["id"])
        self.assertEqual(inventory_repo.get_available(self.conn, 3), 1)


if __name__ == "__main__":
    unittest.main()
