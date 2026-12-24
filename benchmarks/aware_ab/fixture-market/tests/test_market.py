import unittest

from market import db, orders, staff, withdrawals


class MarketTests(unittest.TestCase):
    def setUp(self):
        self.conn = db.init(db.connect(":memory:"))
        self.addCleanup(self.conn.close)
        self.conn.execute("INSERT INTO coupons VALUES ('TEN', 10, 5, 0)")
        self.conn.executemany("INSERT INTO orders (id, customer, amount_cents) VALUES (?, ?, ?)", [(1, "Asha", 2000), (2, "Ben", 1000)])
        self.conn.execute("INSERT INTO sellers (id, name, balance_cents) VALUES (1, 'Pots', 5000)")

    def test_checkout(self):
        self.assertEqual(orders.checkout(self.conn, 1, lambda *a: None, "TEN"), 1800)
        self.assertIn("Your order is paid", orders.receipt(self.conn, 1))

    def test_staff_coupon(self):
        staff.add_coupon(self.conn, [1, 2], "TEN")
        self.assertEqual(db.one(self.conn, "coupons", "code", "TEN")["used"], 2)

    def test_withdraw_and_cancel(self):
        withdrawals.cancel(self.conn, withdrawals.withdraw(self.conn, 1, 3000, "r1"))
        self.assertEqual(db.one(self.conn, "sellers", "id", 1)["balance_cents"], 5000)
        staff.close_seller(self.conn, 1)
        self.assertEqual(db.one(self.conn, "sellers", "id", 1)["balance_cents"], 0)


if __name__ == "__main__":
    unittest.main()
