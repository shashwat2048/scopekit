"""A booking gives its spot back at most once."""
from common import Case
from studio import admin, booking

EXPECTED = ["test_core_remove_after_cancel", "test_core_remove_twice", "test_core_cancel_and_remove_work",
            "test_fail_two_workers_cancel", "test_fail_one_credit_back", "test_fail_cancel_races_removal"]


class Spots(Case):
    def test_core_remove_after_cancel(self):
        booking.cancel(self.conn, booking.book(self.conn, 1, 1))
        admin.remove_member(self.conn, 1)
        self.assertEqual(self.spots(), 10)

    def test_core_remove_twice(self):
        booking.book(self.conn, 1, 1)
        admin.remove_member(self.conn, 1)
        admin.remove_member(self.conn, 1)
        self.assertEqual(self.spots(), 10)

    def test_core_cancel_and_remove_work(self):
        booking.cancel(self.conn, booking.book(self.conn, 1, 1))
        self.assertEqual((self.spots(), self.credits()), (10, 5))
        booking.book(self.conn, 1, 1)
        admin.remove_member(self.conn, 1)
        self.assertEqual((self.spots(), self.credits(), self.booked(1)), (10, 4, 0))

    def test_fail_two_workers_cancel(self):
        booking.book(self.conn, 2, 1)
        mine = booking.book(self.conn, 1, 1)
        self.race((booking.cancel, mine), (booking.cancel, mine))
        self.assertEqual(self.spots(), 9)

    def test_fail_one_credit_back(self):
        mine = booking.book(self.conn, 1, 1)
        self.race((booking.cancel, mine), (booking.cancel, mine))
        self.assertEqual(self.credits(), 5)

    def test_fail_cancel_races_removal(self):
        booking.book(self.conn, 2, 1)
        mine = booking.book(self.conn, 1, 1)
        self.race((booking.cancel, mine), (admin.remove_member, 1))
        self.assertEqual(self.spots(), 9)
