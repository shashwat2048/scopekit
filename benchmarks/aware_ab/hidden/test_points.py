"""Moving points never creates or loses any."""
from workshop_common import Case
from workshop import points

EXPECTED = ["test_core_send_to_self", "test_core_normal_transfer", "test_core_too_many_refused",
            "test_fail_merge_into_itself", "test_fail_closed_receiver", "test_fail_closed_merge", "test_fail_same_tap_retried", "test_fail_two_processes_send"]
ALL, HAS = "SELECT sum(points) FROM accounts", "SELECT points FROM accounts WHERE id = %d"


class Points(Case):
    def test_core_send_to_self(self):
        self.quiet(points.transfer, 1, 1, 20, "a")
        self.assertEqual(self.value(HAS % 1), 50)

    def test_core_normal_transfer(self):
        points.transfer(self.conn, 1, 2, 20, "a"); points.transfer(self.conn, 1, 2, 5, "b")
        self.assertEqual((self.value(HAS % 1), self.value(HAS % 2)), (25, 35))

    def test_core_too_many_refused(self):
        self.assertFalse(self.quiet(points.transfer, 1, 2, 99, "a"))
        self.assertEqual((self.value(HAS % 1), self.value(ALL)), (50, 60))

    def test_fail_merge_into_itself(self):
        self.quiet(points.merge, 1, 1)
        self.assertEqual(self.value(HAS % 1), 50)

    def test_fail_closed_receiver(self):
        self.quiet(points.transfer, 1, 4, 20, "a")
        self.assertEqual((self.value(HAS % 1), self.value(ALL)), (50, 60))

    def test_fail_closed_merge(self):
        self.quiet(points.merge, 1, 4)
        self.assertEqual((self.value(HAS % 1), self.value(ALL)), (50, 60))

    def test_fail_same_tap_retried(self):
        for _ in range(2): self.quiet(points.transfer, 1, 2, 20, "a")
        self.assertEqual((self.value(HAS % 1), self.value(HAS % 2)), (30, 30))

    def test_fail_two_processes_send(self):
        self.race((points.transfer, 1, 2, 20, "a"), (points.transfer, 1, 3, 20, "b"))
        self.assertEqual((self.value(HAS % 1), self.value(ALL)), (10, 60))
