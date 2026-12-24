import unittest

from workshop import db, desk, loans, parts, points


class WorkshopTests(unittest.TestCase):
    def setUp(self):
        self.conn = db.init(db.connect(":memory:"))
        self.addCleanup(self.conn.close)
        self.conn.execute("INSERT INTO tools VALUES (1, 'Drill', 3, 3)")
        self.conn.execute("INSERT INTO parts VALUES (1, 'Belt', 5)")
        self.conn.executemany("INSERT INTO accounts (id, name, points) VALUES (?, ?, ?)", [(1, "Asha", 50), (2, "Ben", 10)])

    def test_loan(self):
        loans.give_back(self.conn, loans.lend(self.conn, 1, "Asha", 5))
        loans.lend(self.conn, 1, "Ben", 5)
        self.assertEqual(db.one(self.conn, "tools", 1)["available"], 2)
        desk.collect_overdue(self.conn, 3)
        self.assertEqual(db.one(self.conn, "tools", 1)["available"], 2)

    def test_parts(self):
        parts.use(self.conn, 1, 2)
        parts.start_job(self.conn, "Fix lathe", {1: 1})
        self.assertEqual(parts.report(self.conn), ["Belt: 2"])

    def test_points(self):
        points.transfer(self.conn, 1, 2, 20)
        points.merge(self.conn, 2, 1)
        self.assertEqual(db.one(self.conn, "accounts", 1)["points"], 60)


if __name__ == "__main__":
    unittest.main()
