import unittest

from orderdesk.api import dispatch
from tests.helpers import ALICE, BOB, SAM, demo_db


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.conn = demo_db()

    def test_unknown_route(self):
        status, body = dispatch(self.conn, "GET", "/nope")
        self.assertEqual((status, body["error"]["code"]), (404, "not_found"))

    def test_product_detail(self):
        status, body = dispatch(self.conn, "GET", "/products/1")
        self.assertEqual((status, body["sku"]), (200, "OFA-1"))

    def test_order_requires_sign_in(self):
        status, body = dispatch(self.conn, "POST", "/orders", {"items": [{"product_id": 1}]})
        self.assertEqual((status, body["error"]["code"]), (401, "unauthorized"))

    def test_only_owner_or_staff_can_read_an_order(self):
        status, order = dispatch(self.conn, "POST", "/orders", {"items": [{"product_id": 1}]}, ALICE)
        self.assertEqual(status, 201)
        path = f"/orders/{order['id']}"
        self.assertEqual(dispatch(self.conn, "GET", path, actor=BOB)[0], 403)
        self.assertEqual(dispatch(self.conn, "GET", path, actor=SAM)[0], 200)

    def test_goodwill_credit_is_staff_only(self):
        path = "/admin/customers/1/credit"
        self.assertEqual(dispatch(self.conn, "POST", path, {"amount_cents": 500}, ALICE)[0], 403)
        self.assertEqual(dispatch(self.conn, "POST", path, {"amount_cents": 500}, SAM),
                         (200, {"balance_cents": 500}))


if __name__ == "__main__":
    unittest.main()
