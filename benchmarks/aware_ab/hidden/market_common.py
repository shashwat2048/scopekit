"""Shared setup for the Market checks."""
import sqlite3
import tempfile
import threading
import shutil
import unittest
from pathlib import Path

from market import db


class Pausing(sqlite3.Connection):
    barrier, paused = None, False

    def execute(self, sql, *args):
        cursor = super().execute(sql, *args)
        if self.barrier is not None and not self.paused and sql.strip().lower().startswith("select"):
            self.paused = True
            try: self.barrier.wait(timeout=1.0)
            except threading.BrokenBarrierError: pass
        return cursor


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp(prefix="market-")
        self.addCleanup(shutil.rmtree, folder, True)
        self.path = str(Path(folder)/"market.sqlite")
        self.conn = db.init(db.connect(self.path))
        self.addCleanup(self.conn.close)
        self.conn.executemany("INSERT INTO coupons (code, percent, max_uses, used) VALUES (?, ?, ?, ?)", [("TEN", 10, 5, 0), ("LAST", 50, 5, 4)])
        self.conn.executemany("INSERT INTO orders (id, customer, amount_cents) VALUES (?, ?, ?)", [(i, f"c{i}", 1000) for i in range(1, 6)])
        self.conn.executemany("INSERT INTO sellers (id, name, balance_cents) VALUES (?, ?, ?)", [(1, "Pots", 5000), (2, "Mugs", 100)])
        self.charges = []

    def charge(self, order_id, cents): self.charges.append((order_id, cents))

    def decline(self, order_id, cents): raise RuntimeError("card declined")

    def value(self, sql): return self.conn.execute(sql).fetchone()[0]

    def quiet(self, action, *args):
        try: action(self.conn, *args)
        except Exception:
            if self.conn.in_transaction: self.conn.execute("ROLLBACK")
            return False
        return True

    def race(self, *calls):
        barrier, done = threading.Barrier(len(calls)), []

        def worker(action, args):
            conn = sqlite3.connect(self.path, timeout=5, isolation_level=None, factory=Pausing)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            conn.barrier = barrier
            try: action(conn, *args); done.append(True)
            except Exception: done.append(False)
            finally: conn.close()

        threads = [threading.Thread(target=worker, args=(a, args)) for a, *args in calls]
        for t in threads: t.start()
        for t in threads: t.join(30)
        return done
