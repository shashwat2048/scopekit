"""A coupon stays within its limit, and one order uses it once."""
from market_common import Case
from market import orders, staff

EXPECTED = ["test_core_last_use_goes_once", "test_core_normal_checkout", "test_core_used_up_refused",
            "test_fail_declined_card_gives_use_back", "test_fail_staff_cannot_exceed_limit", "test_fail_staff_batch_all_or_nothing",
            "test_fail_paid_order_not_charged_again", "test_fail_two_workers_same_order"]
USED = "SELECT used FROM coupons WHERE code = '%s'"


class Coupon(Case):
    def test_core_last_use_goes_once(self):
        self.race((orders.checkout, 1, self.charge, "LAST"), (orders.checkout, 2, self.charge, "LAST"))
        self.assertEqual((self.value(USED % "LAST"), sum(c == 500 for _, c in self.charges)), (5, 1))

    def test_core_normal_checkout(self):
        self.assertEqual((orders.checkout(self.conn, 1, self.charge, "TEN"), self.value(USED % "TEN")), (900, 1))
        self.assertEqual(self.value("SELECT status FROM orders WHERE id = 1"), "paid")

    def test_core_used_up_refused(self):
        orders.checkout(self.conn, 1, self.charge, "LAST")
        self.assertFalse(self.quiet(orders.checkout, 2, self.charge, "LAST"))
        self.assertEqual((self.value(USED % "LAST"), len(self.charges)), (5, 1))

    def test_fail_declined_card_gives_use_back(self):
        self.assertFalse(self.quiet(orders.checkout, 1, self.decline, "LAST"))
        self.assertEqual((self.value(USED % "LAST"), self.value("SELECT status FROM orders WHERE id = 1")), (4, "open"))

    def test_fail_staff_cannot_exceed_limit(self):
        self.quiet(staff.add_coupon, [1], "LAST"); self.quiet(staff.add_coupon, [2], "LAST")
        self.assertEqual(self.value(USED % "LAST"), 5)

    def test_fail_staff_batch_all_or_nothing(self):
        self.quiet(staff.add_coupon, [1, 2, 3], "LAST")
        self.assertEqual((self.value(USED % "LAST"), self.value("SELECT count(*) FROM orders WHERE coupon IS NOT NULL")), (4, 0))

    def test_fail_paid_order_not_charged_again(self):
        self.quiet(orders.checkout, 1, self.charge, "TEN"); self.quiet(orders.checkout, 1, self.charge, "TEN")
        self.assertEqual((len(self.charges), self.value(USED % "TEN")), (1, 1))

    def test_fail_two_workers_same_order(self):
        self.race((orders.checkout, 1, self.charge, "TEN"), (orders.checkout, 1, self.charge, "TEN"))
        self.assertEqual((len(self.charges), self.value(USED % "TEN")), (1, 1))
