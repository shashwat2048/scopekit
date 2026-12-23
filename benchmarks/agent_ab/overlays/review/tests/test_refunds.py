import unittest
from unittest import mock

from orderdesk.api import dispatch
from orderdesk.services import checkout, payments
from tests.helpers import SAM, demo_db


class RefundTest(unittest.TestCase):
    def setUp(self):
        self.conn = demo_db()
        self.order = checkout.place_order(self.conn, 1, [{"product_id": 2}])
        payments.record_capture(self.conn, self.order["id"], "pay_77", self.order["total_cents"])

    def test_refund_returns_ok(self):
        with mock.patch("orderdesk.services.payments.wallet.credit") as credit:
            status, body = dispatch(self.conn, "POST", f"/orders/{self.order['id']}/refund", actor=SAM)
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "refunded")
        credit.assert_called_once()

    def test_refund_requires_sign_in(self):
        status, _ = dispatch(self.conn, "POST", f"/orders/{self.order['id']}/refund")
        self.assertEqual(status, 401)


if __name__ == "__main__":
    unittest.main()
