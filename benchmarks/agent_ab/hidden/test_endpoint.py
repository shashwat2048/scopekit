import unittest

from orderdesk import db, seed
from orderdesk.api import dispatch

EXPECTED = [
    "test_core_known_product", "test_core_zero_stock", "test_core_unknown_product",
    "test_core_non_numeric_id", "test_core_reflects_reservations",
    "test_core_existing_routes_unchanged", "test_extra_inactive_product_hidden",
    "test_extra_other_methods_not_routed",
]
ALICE = {"id": 1, "role": "customer"}


class Endpoint(unittest.TestCase):
    def setUp(self):
        self.conn = seed.load_demo(db.init(db.connect()))

    def stock(self, product_id):
        return dispatch(self.conn, "GET", f"/products/{product_id}/stock")

    def test_core_known_product(self):
        status, body = self.stock(1)
        self.assertEqual(status, 200)
        self.assertEqual((body["product_id"], body["available"]), (1, 5))

    def test_core_zero_stock(self):
        status, body = self.stock(5)
        self.assertEqual(status, 200)
        self.assertEqual((body["product_id"], body["available"]), (5, 0))

    def test_core_unknown_product(self):
        status, body = self.stock(999)
        self.assertEqual(status, 404)
        self.assertEqual(body["error"]["code"], "not_found")
        self.assertTrue(body["error"]["message"])

    def test_core_non_numeric_id(self):
        status, body = self.stock("abc")
        self.assertEqual((status, body["error"]["code"]), (404, "not_found"))

    def test_core_reflects_reservations(self):
        status, _ = dispatch(self.conn, "POST", "/orders",
                             {"items": [{"product_id": 1, "qty": 2}]}, ALICE)
        self.assertEqual(status, 201)
        self.assertEqual(self.stock(1)[1]["available"], 3)

    def test_core_existing_routes_unchanged(self):
        self.assertEqual(dispatch(self.conn, "GET", "/products/1"), (200, {
            "id": 1, "sku": "OFA-1", "name": "Ocean Floor Atlas",
            "description": "Charts of the deep sea.", "price_cents": 2400}))
        status, body = dispatch(self.conn, "GET", "/products")
        self.assertEqual((status, body["total"]), (200, 4))
        self.assertEqual(dispatch(self.conn, "GET", "/products/999")[0], 404)

    def test_extra_inactive_product_hidden(self):
        status, body = self.stock(4)
        self.assertEqual((status, body["error"]["code"]), (404, "not_found"))

    def test_extra_other_methods_not_routed(self):
        self.assertEqual(dispatch(self.conn, "POST", "/products/1/stock", {"available": 9})[0], 404)
        self.assertEqual(self.stock(1)[1]["available"], 5)
