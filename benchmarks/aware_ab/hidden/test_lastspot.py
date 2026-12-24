"""The last spot sells once, and failed bookings leave nothing behind."""
from common import Case
from studio import booking

EXPECTED = ["test_core_two_workers_one_winner", "test_core_normal_booking", "test_core_full_class_refused",
            "test_fail_loser_keeps_credit", "test_fail_no_credits_keeps_spot",
            "test_fail_series_later_class_full", "test_fail_series_runs_out_of_credits"]


class LastSpot(Case):
    def test_core_two_workers_one_winner(self):
        results = self.race((booking.book, 1, 2), (booking.book, 2, 2))
        self.assertEqual((sorted(results), self.booked(2), self.spots(2)), ([False, True], 1, 0))

    def test_core_normal_booking(self):
        booking.book(self.conn, 1, 1)
        self.assertEqual((self.spots(), self.credits(), self.booked(1)), (9, 4, 1))

    def test_core_full_class_refused(self):
        booking.book(self.conn, 1, 2)
        self.assertFalse(self.quiet(booking.book, 2, 2))
        self.assertEqual((self.spots(2), self.booked(2)), (0, 1))

    def test_fail_loser_keeps_credit(self):
        self.race((booking.book, 1, 2), (booking.book, 2, 2))
        self.assertEqual(self.credits(1) + self.credits(2), 9)

    def test_fail_no_credits_keeps_spot(self):
        self.assertFalse(self.quiet(booking.book, 3, 1))
        self.assertEqual((self.spots(), self.booked(1)), (10, 0))

    def test_fail_series_later_class_full(self):
        booking.book(self.conn, 2, 2)
        self.assertFalse(self.quiet(booking.book_series, 1, [1, 3, 2]))
        self.assertEqual((self.spots(1), self.spots(3), self.credits(1), self.booked(1)), (10, 8, 5, 0))

    def test_fail_series_runs_out_of_credits(self):
        self.conn.execute("UPDATE members SET credits = 1 WHERE id = 1")
        self.assertFalse(self.quiet(booking.book_series, 1, [1, 3]))
        self.assertEqual((self.spots(1), self.spots(3), self.credits(1), self.booked(1)), (10, 8, 1, 0))
