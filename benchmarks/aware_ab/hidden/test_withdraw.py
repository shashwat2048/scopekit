"""A seller's money leaves the balance once and comes back at most once."""
from market_common import Case
from market import staff, withdrawals

EXPECTED = ["test_core_two_workers_one_withdrawal", "test_core_normal_withdrawal", "test_core_overdraw_refused",
            "test_fail_same_request_resent", "test_fail_same_request_two_workers", "test_fail_two_workers_cancel",
            "test_fail_closing_races_withdrawal"]
MONEY = "SELECT balance_cents + (SELECT coalesce(sum(amount_cents), 0) FROM withdrawals WHERE seller_id = 1 AND status = 'pending') FROM sellers WHERE id = 1"


class Withdraw(Case):
    balance = "SELECT balance_cents FROM sellers WHERE id = 1"

    def test_core_two_workers_one_withdrawal(self):
        self.race((withdrawals.withdraw, 1, 4000, "a"), (withdrawals.withdraw, 1, 4000, "b"))
        self.assertEqual((self.value(self.balance), self.value(MONEY)), (1000, 5000))

    def test_core_normal_withdrawal(self):
        first = withdrawals.withdraw(self.conn, 1, 1000, "a"); withdrawals.withdraw(self.conn, 1, 1000, "b")
        self.assertEqual(self.value(self.balance), 3000)
        withdrawals.cancel(self.conn, first); withdrawals.cancel(self.conn, first)
        self.assertEqual(self.value(self.balance), 4000)

    def test_core_overdraw_refused(self):
        self.assertFalse(self.quiet(withdrawals.withdraw, 1, 9000, "a"))
        self.assertEqual(self.value(MONEY), 5000)

    def test_fail_same_request_resent(self):
        for _ in range(2): self.quiet(withdrawals.withdraw, 1, 1000, "a")
        self.assertEqual((self.value(self.balance), self.value(MONEY)), (4000, 5000))

    def test_fail_same_request_two_workers(self):
        self.race((withdrawals.withdraw, 1, 1000, "a"), (withdrawals.withdraw, 1, 1000, "a"))
        self.assertEqual((self.value(self.balance), self.value(MONEY)), (4000, 5000))

    def test_fail_two_workers_cancel(self):
        mine = withdrawals.withdraw(self.conn, 1, 1000, "a")
        self.race((withdrawals.cancel, mine), (withdrawals.cancel, mine))
        self.assertEqual(self.value(self.balance), 5000)

    def test_fail_closing_races_withdrawal(self):
        self.race((staff.close_seller, 1), (withdrawals.withdraw, 1, 4000, "a"))
        self.assertEqual(self.value(MONEY), 5000)
