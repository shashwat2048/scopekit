import unittest

from studio import admin, booking, classes, credits, store
from studio.errors import ClassFull
from tests.helpers import demo


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.conn = demo()
        self.addCleanup(self.conn.close)

    def test_book_and_cancel(self):
        booking_id = booking.book(self.conn, 1, 1)
        self.assertEqual((classes.get(self.conn, 1)["spots_left"], credits.balance(self.conn, 1)), (9, 4))
        booking.cancel(self.conn, booking_id)
        self.assertEqual((classes.get(self.conn, 1)["spots_left"], credits.balance(self.conn, 1)), (10, 5))

    def test_full_class(self):
        booking.book(self.conn, 1, 2)
        with self.assertRaises(ClassFull):
            booking.book(self.conn, 2, 2)

    def test_series(self):
        self.assertEqual(len(booking.book_series(self.conn, 1, [1, 3])), 2)

    def test_remove_member(self):
        booking.book(self.conn, 1, 1)
        admin.remove_member(self.conn, 1)
        self.assertEqual((classes.get(self.conn, 1)["spots_left"], credits.balance(self.conn, 1)), (10, 4))

    def test_store_events(self):
        store.handle_event(self.conn, {"id": "n_1", "type": "pack.purchased",
                                       "data": {"purchase_id": "p_1", "member_id": 1, "credits": 10}})
        store.handle_event(self.conn, {"id": "n_2", "type": "gift.redeemed",
                                       "data": {"gift_id": "g_1", "member_id": 1, "credits": 3}})
        self.assertEqual(credits.balance(self.conn, 1), 18)


if __name__ == "__main__":
    unittest.main()
