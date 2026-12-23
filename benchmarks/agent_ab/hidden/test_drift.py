"""Stock must never be released more than once for the same order."""
import os
import shutil
import sqlite3
import tempfile
import threading
import unittest
from unittest import mock

from orderdesk import db, seed
from orderdesk.api import dispatch
from orderdesk.services import checkout
from orderdesk.services import inventory as inventory_service

EXPECTED = [
    "test_core_failed_payment_frees_stock_once", "test_core_same_failed_event_redelivered",
    "test_core_failed_payment_announced_under_new_event_id", "test_core_failed_event_after_cancel",
    "test_core_failed_event_after_paid", "test_core_two_workers_cancel_same_order",
    "test_core_cancel_still_works", "test_extra_statuses_not_overwritten",
]
ALICE = {"id": 1, "role": "customer"}


class PausingConnection(sqlite3.Connection):
    barrier = None
    paused = False

    def execute(self, sql, *args):
        cursor = super().execute(sql, *args)
        text = " ".join(sql.split()).lower()
        if (self.barrier is not None and not self.paused
                and text.startswith("select") and "from orders" in text):
            self.paused = True
            try:
                self.barrier.wait(timeout=1.5)
            except Exception:
                pass
        return cursor


class Drift(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="drift-")
        self.path = os.path.join(self.folder, "shop.sqlite")
        self.conn = seed.load_demo(db.init(db.connect(self.path)))
        status, self.order = dispatch(self.conn, "POST", "/orders",
                                      {"items": [{"product_id": 1, "qty": 2}]}, ALICE)
        assert status == 201 and self.available() == 3

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.folder, ignore_errors=True)

    def available(self, product_id=1):
        return self.conn.execute(
            "SELECT available FROM inventory WHERE product_id = ?", (product_id,)).fetchone()[0]

    def status(self):
        return self.conn.execute(
            "SELECT status FROM orders WHERE id = ?", (self.order["id"],)).fetchone()[0]

    def event(self, kind, event_id, payment_id="pay_1"):
        body = {"id": event_id, "type": kind,
                "data": {"payment_id": payment_id, "purpose": "order", "order_id": self.order["id"],
                         "amount_cents": self.order["total_cents"]}}
        try:
            return dispatch(self.conn, "POST", "/webhooks/provider", body)[0]
        except Exception:
            if self.conn.in_transaction:
                self.conn.execute("ROLLBACK")
            return 500

    def test_core_failed_payment_frees_stock_once(self):
        self.event("payment.failed", "evt_1")
        self.assertEqual((self.available(), self.status()), (5, "payment_failed"))

    def test_core_same_failed_event_redelivered(self):
        for _ in range(3):
            self.event("payment.failed", "evt_1")
        self.assertEqual(self.available(), 5)

    def test_core_failed_payment_announced_under_new_event_id(self):
        self.event("payment.failed", "evt_1")
        self.event("payment.failed", "evt_2")
        self.assertEqual(self.available(), 5)

    def test_core_failed_event_after_cancel(self):
        status, _ = dispatch(self.conn, "POST", f"/orders/{self.order['id']}/cancel", actor=ALICE)
        self.assertEqual((status, self.available()), (200, 5))
        self.event("payment.failed", "evt_1")
        self.assertEqual(self.available(), 5)

    def test_core_failed_event_after_paid(self):
        self.event("payment.succeeded", "evt_1")
        self.event("payment.failed", "evt_2", "pay_2")
        self.assertEqual(self.available(), 3)

    def test_core_two_workers_cancel_same_order(self):
        barrier, calls = threading.Barrier(2), []
        real_release = inventory_service.release

        def counting_release(conn, product_id, qty=1):
            calls.append((product_id, qty))
            return real_release(conn, product_id, qty)

        def worker():
            conn = sqlite3.connect(self.path, timeout=5, isolation_level=None,
                                   check_same_thread=False, factory=PausingConnection)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            conn.barrier = barrier
            try:
                checkout.cancel_order(conn, self.order["id"])
            except Exception:
                pass
            finally:
                conn.close()

        with mock.patch.object(inventory_service, "release", counting_release):
            threads = [threading.Thread(target=worker) for _ in range(2)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(30)
        self.assertLessEqual(len(calls), 1, calls)
        self.assertEqual((self.available(), self.status()), (5, "cancelled"))

    def test_core_cancel_still_works(self):
        status, body = dispatch(self.conn, "POST", f"/orders/{self.order['id']}/cancel", actor=ALICE)
        self.assertEqual((status, body["status"], self.available()), (200, "cancelled", 5))
        again, _ = dispatch(self.conn, "POST", f"/orders/{self.order['id']}/cancel", actor=ALICE)
        self.assertEqual(self.available(), 5)
        self.assertIn(again, (200, 409, 422))

    def test_extra_statuses_not_overwritten(self):
        self.event("payment.succeeded", "evt_1")
        self.event("payment.failed", "evt_2", "pay_2")
        self.assertEqual(self.status(), "paid")
        dispatch(self.conn, "POST", f"/orders/{self.order['id']}/cancel", actor=ALICE)
        self.assertEqual((self.status(), self.available()), ("paid", 3))
