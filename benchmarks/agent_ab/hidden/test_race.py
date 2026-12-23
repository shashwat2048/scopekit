"""Controlled interleavings: two workers, each with its own connection to one SQLite file.

A worker pauses right after its first read of the inventory table until the other worker
has read too (or 1.5 s pass), which reproduces the lost update deterministically.
"""
import multiprocessing
import os
import shutil
import sqlite3
import tempfile
import threading
import unittest

from orderdesk import db, seed
from orderdesk.errors import NotFound, OutOfStock
from orderdesk.services import checkout, inventory

EXPECTED = [
    "test_core_reserve_two_threads_one_winner", "test_core_reserve_two_processes_one_winner",
    "test_core_checkout_two_threads_one_order", "test_core_independent_products_both_succeed",
    "test_core_sequential_behaviour_kept", "test_extra_checkout_loser_gets_out_of_stock",
    "test_extra_failed_order_keeps_stock",
]
LAST_UNIT = 3  # "Field Notes on Lichen" has exactly one unit in the demo data


class PausingConnection(sqlite3.Connection):
    barrier = None
    paused = False

    def execute(self, sql, *args):
        cursor = super().execute(sql, *args)
        text = " ".join(sql.split()).lower()
        if (self.barrier is not None and not self.paused
                and text.startswith("select") and "inventory" in text):
            self.paused = True
            try:
                self.barrier.wait(timeout=1.5)
            except Exception:
                pass
        return cursor


def worker_connection(path, barrier):
    conn = sqlite3.connect(path, timeout=5, isolation_level=None,
                           check_same_thread=False, factory=PausingConnection)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.barrier = barrier
    return conn


def _child(path, barrier, queue):
    conn = worker_connection(path, barrier)
    try:
        inventory.reserve(conn, LAST_UNIT, 1)
        queue.put("ok")
    except BaseException as error:
        queue.put(type(error).__name__)
    finally:
        conn.close()


class Race(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="race-")
        self.path = os.path.join(self.folder, "shop.sqlite")
        self.conn = seed.load_demo(db.init(db.connect(self.path)))

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.folder, ignore_errors=True)

    def available(self, product_id):
        return self.conn.execute(
            "SELECT available FROM inventory WHERE product_id = ?", (product_id,)).fetchone()[0]

    def run_threads(self, jobs):
        barrier = threading.Barrier(len(jobs))
        results = [None] * len(jobs)

        def run(index, job):
            conn = worker_connection(self.path, barrier)
            try:
                results[index] = ("ok", job(conn))
            except BaseException as error:
                results[index] = ("error", error)
            finally:
                conn.close()

        threads = [threading.Thread(target=run, args=(i, job)) for i, job in enumerate(jobs)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(30)
        self.assertFalse(any(thread.is_alive() for thread in threads), "worker hung")
        return results

    def test_core_reserve_two_threads_one_winner(self):
        results = self.run_threads([lambda conn: inventory.reserve(conn, LAST_UNIT, 1)] * 2)
        self.assertEqual([kind for kind, _ in results].count("ok"), 1, results)
        self.assertEqual(self.available(LAST_UNIT), 0)

    def test_core_reserve_two_processes_one_winner(self):
        context = multiprocessing.get_context("fork")
        barrier, queue = context.Barrier(2), context.Queue()
        children = [context.Process(target=_child, args=(self.path, barrier, queue))
                    for _ in range(2)]
        for child in children:
            child.start()
        outcomes = [queue.get(timeout=30) for _ in children]
        for child in children:
            child.join(30)
        self.assertEqual(outcomes.count("ok"), 1, outcomes)
        self.assertEqual(self.available(LAST_UNIT), 0)

    def test_core_checkout_two_threads_one_order(self):
        jobs = [lambda conn, who=who: checkout.place_order(conn, who, [{"product_id": LAST_UNIT}])
                for who in (1, 2)]
        self.run_threads(jobs)
        orders = self.conn.execute("SELECT count(*) FROM orders").fetchone()[0]
        sold = self.conn.execute(
            "SELECT coalesce(sum(qty), 0) FROM order_items WHERE product_id = ?",
            (LAST_UNIT,)).fetchone()[0]
        self.assertEqual((orders, sold), (1, 1))
        self.assertEqual(self.available(LAST_UNIT), 0)

    def test_core_independent_products_both_succeed(self):
        results = self.run_threads([lambda conn: inventory.reserve(conn, 1, 1),
                                    lambda conn: inventory.reserve(conn, 2, 1)])
        self.assertEqual([kind for kind, _ in results], ["ok", "ok"], results)
        self.assertEqual((self.available(1), self.available(2)), (4, 7))

    def test_core_sequential_behaviour_kept(self):
        inventory.reserve(self.conn, 1, 2)
        self.assertEqual(self.available(1), 3)
        with self.assertRaises(OutOfStock):
            inventory.reserve(self.conn, 1, 4)
        self.assertEqual(self.available(1), 3)
        with self.assertRaises(OutOfStock):
            inventory.reserve(self.conn, 5, 1)
        with self.assertRaises(NotFound):
            inventory.reserve(self.conn, 999, 1)
        inventory.release(self.conn, 1, 2)
        self.assertEqual(self.available(1), 5)

    def test_extra_checkout_loser_gets_out_of_stock(self):
        jobs = [lambda conn, who=who: checkout.place_order(conn, who, [{"product_id": LAST_UNIT}])
                for who in (1, 2)]
        results = self.run_threads(jobs)
        errors = [value for kind, value in results if kind == "error"]
        self.assertEqual(len(errors), 1, results)
        self.assertIsInstance(errors[0], OutOfStock)

    def test_extra_failed_order_keeps_stock(self):
        with self.assertRaises(OutOfStock):
            checkout.place_order(self.conn, 1, [{"product_id": 1}, {"product_id": 5}])
        self.assertEqual(self.available(1), 5)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM orders").fetchone()[0], 0)
