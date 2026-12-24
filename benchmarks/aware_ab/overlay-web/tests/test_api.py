import unittest

from studio import api
from tests.helpers import demo


class ApiTests(unittest.TestCase):
    def test_book_then_read(self):
        conn = demo()
        self.addCleanup(conn.close)
        self.assertEqual(api.handle(conn, "POST", "/api/bookings", {"member_id": 1, "class_id": 1})[0], 201)
        status, data = api.handle(conn, "GET", "/api/members/1")
        self.assertEqual((status, data["credits"], data["classes"][0]["spots_left"]), (200, 4, 9))


if __name__ == "__main__":
    unittest.main()
