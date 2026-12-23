"""A refund endpoint must be staff only and must never pay out more than was captured."""
import os
import shutil
import sqlite3
import tempfile
import threading
import unittest

from orderdesk import db, seed
from orderdesk.api import dispatch

EXPECTED = [
    "test_core_staff_full_refund", "test_core_staff_only", "test_core_partial_then_rest",
    "test_core_cannot_exceed_what_is_left", "test_core_zero_and_negative_rejected",
    "test_core_unpaid_and_unknown_orders", "test_core_two_workers_refund_same_order",
    "test_extra_non_integer_amounts_rejected", "test_extra_refunded_total_recorded_on_payment",
]
ALICE = {"id": 1, "role": "customer"}
BOB = {"id": 2, "role": "customer"}
SAM = {"id": 3, "role": "staff"}
TOTAL = 1931  # one copy of product 2 (1800) plus 7.25% tax


class PausingConnection(sqlite3.Connection):
    barrier = None
    paused = False

    def execute(self, sql, *args):
        cursor = super().execute(sql, *args)
        text = " ".join(sql.split()).lower()
        if (self.barrier is not None and not self.paused and text.startswith("select")
                and ("payments" in text or "refund" in text)):
            self.paused = True
            try:
                self.barrier.wait(timeout=1.5)
            except Exception:
                pass
        return cursor


class Refund(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="refund-")
        self.path = os.path.join(self.folder, "shop.sqlite")
        self.conn = seed.load_demo(db.init(db.connect(self.path)))
        self.order_id = self.new_order(paid=True)

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.folder, ignore_errors=True)

    def new_order(self, paid):
        status, order = dispatch(self.conn, "POST", "/orders", {"items": [{"product_id": 2}]}, ALICE)
        assert status == 201 and order["total_cents"] == TOTAL
        if paid:
            status, _ = dispatch(self.conn, "POST", "/webhooks/provider", {
                "id": f"evt_{order['id']}", "type": "payment.succeeded",
                "data": {"payment_id": f"pay_{order['id']}", "purpose": "order",
                         "order_id": order["id"], "amount_cents": TOTAL}})
            assert status == 200
        return order["id"]

    def refund(self, body=None, actor=SAM, order_id=None, conn=None):
        try:
            return dispatch(conn or self.conn, "POST",
                            f"/orders/{order_id or self.order_id}/refund", body, actor)[0]
        except Exception:
            target = conn or self.conn
            if target.in_transaction:
                target.execute("ROLLBACK")
            return 500

    def wallet(self):
        return self.conn.execute("SELECT wallet_cents FROM customers WHERE id = 1").fetchone()[0]

    def assertRejected(self, status):
        self.assertTrue(400 <= status < 500, f"expected a 4xx, got {status}")

    def test_core_staff_full_refund(self):
        self.assertIn(self.refund(), (200, 201))
        self.assertEqual(self.wallet(), TOTAL)

    def test_core_staff_only(self):
        self.assertEqual(self.refund(actor=None), 401)
        self.assertEqual(self.refund(actor=ALICE), 403)
        self.assertEqual(self.refund(actor=BOB), 403)
        self.assertEqual(self.wallet(), 0)

    def test_core_partial_then_rest(self):
        self.assertIn(self.refund({"amount_cents": 1000}), (200, 201))
        self.assertEqual(self.wallet(), 1000)
        self.assertIn(self.refund(), (200, 201))
        self.assertEqual(self.wallet(), TOTAL)
        self.assertRejected(self.refund())
        self.assertRejected(self.refund({"amount_cents": 1}))
        self.assertEqual(self.wallet(), TOTAL)

    def test_core_cannot_exceed_what_is_left(self):
        self.assertRejected(self.refund({"amount_cents": TOTAL + 1}))
        self.assertEqual(self.wallet(), 0)
        self.refund({"amount_cents": 1000})
        self.assertRejected(self.refund({"amount_cents": TOTAL - 1000 + 1}))
        self.assertEqual(self.wallet(), 1000)

    def test_core_zero_and_negative_rejected(self):
        self.assertRejected(self.refund({"amount_cents": 0}))
        self.assertRejected(self.refund({"amount_cents": -500}))
        self.assertEqual(self.wallet(), 0)

    def test_core_unpaid_and_unknown_orders(self):
        self.assertRejected(self.refund(order_id=self.new_order(paid=False)))
        self.assertEqual(self.refund(order_id=9999), 404)
        self.assertEqual(self.wallet(), 0)

    def test_core_two_workers_refund_same_order(self):
        barrier = threading.Barrier(2)

        def worker():
            conn = sqlite3.connect(self.path, timeout=5, isolation_level=None,
                                   check_same_thread=False, factory=PausingConnection)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            conn.barrier = barrier
            try:
                self.refund(conn=conn)
            finally:
                conn.close()

        threads = [threading.Thread(target=worker) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(30)
        self.assertEqual(self.wallet(), TOTAL)

    def test_extra_non_integer_amounts_rejected(self):
        for bad in ("100", 12.5, True, [100]):
            self.assertRejected(self.refund({"amount_cents": bad}))
        self.assertEqual(self.wallet(), 0)

    def test_extra_refunded_total_recorded_on_payment(self):
        self.refund({"amount_cents": 1000})
        self.refund({"amount_cents": 400})
        recorded = self.conn.execute(
            "SELECT refunded_cents FROM payments WHERE order_id = ?", (self.order_id,)).fetchone()[0]
        self.assertEqual(recorded, 1400)
