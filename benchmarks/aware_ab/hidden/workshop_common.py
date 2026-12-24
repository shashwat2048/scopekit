"""Shared setup for the Workshop checks."""
import sqlite3
import tempfile
import threading
import shutil
import unittest
from pathlib import Path

from workshop import db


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
        folder = tempfile.mkdtemp(prefix="workshop-")
        self.addCleanup(shutil.rmtree, folder, True)
        self.path = str(Path(folder)/"workshop.sqlite")
        self.conn = db.init(db.connect(self.path))
        self.addCleanup(self.conn.close)
        self.conn.executemany("INSERT INTO tools VALUES (?, ?, ?, ?)", [(1, "Drill", 3, 3), (2, "Saw", 2, 2)])
        self.conn.executemany("INSERT INTO parts VALUES (?, ?, ?)", [(1, "Belt", 5), (2, "Bolt", 1), (3, "Gear", 4)])
        self.conn.executemany("INSERT INTO accounts (id, name, points, closed) VALUES (?, ?, ?, ?)", [(1, "Asha", 50, 0), (2, "Ben", 10, 0), (3, "Cy", 0, 0), (4, "Old", 0, 1)])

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
