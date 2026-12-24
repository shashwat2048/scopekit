"""Shared setup for hidden checks. Never copied into an agent's workspace."""
import os
import shutil
import sqlite3
import tempfile
import threading
import unittest

from studio import db


class Pausing(sqlite3.Connection):
    """Holds each worker after its first read so that both see the same state."""
    barrier = None
    paused = False

    def execute(self, sql, *args):
        cursor = super().execute(sql, *args)
        if self.barrier is not None and not self.paused and sql.strip().lower().startswith("select"):
            self.paused = True
            try:
                self.barrier.wait(timeout=1.0)
            except threading.BrokenBarrierError:
                pass
        return cursor


class Case(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="studio-")
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.path = os.path.join(self.folder, "studio.sqlite")
        self.conn = db.init(db.connect(self.path))
        self.addCleanup(self.conn.close)
        self.conn.executemany("INSERT INTO members (id, name, credits) VALUES (?, ?, ?)",
                              [(1, "Asha", 5), (2, "Ben", 5), (3, "Cy", 0)])
        self.conn.executemany("INSERT INTO classes (id, title, capacity, spots_left) VALUES (?, ?, ?, ?)",
                              [(1, "Yoga", 10, 10), (2, "Spin", 1, 1), (3, "Barre", 8, 8)])

    def spots(self, class_id=1):
        return self.conn.execute("SELECT spots_left FROM classes WHERE id = ?", (class_id,)).fetchone()[0]

    def credits(self, member_id=1):
        return self.conn.execute("SELECT credits FROM members WHERE id = ?", (member_id,)).fetchone()[0]

    def booked(self, class_id):
        return self.conn.execute("SELECT count(*) FROM bookings WHERE class_id = ? AND status = 'booked'",
                                 (class_id,)).fetchone()[0]

    def quiet(self, action, *args):
        """Run a call that may fail, the way a request handler would."""
        try:
            action(self.conn, *args)
            return True
        except Exception:
            if self.conn.in_transaction:
                self.conn.execute("ROLLBACK")
            return False

    def race(self, *actions):
        barrier, results = threading.Barrier(len(actions)), []

        def worker(action, args):
            conn = sqlite3.connect(self.path, timeout=5, isolation_level=None, factory=Pausing)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            conn.barrier = barrier
            try:
                action(conn, *args)
                results.append(True)
            except Exception:
                results.append(False)
            finally:
                conn.close()

        threads = [threading.Thread(target=worker, args=(a, args)) for a, *args in actions]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(30)
        return results
