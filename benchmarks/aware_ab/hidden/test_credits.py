"""One purchase or gift adds credits once."""
from common import Case
from studio import store

EXPECTED = ["test_core_same_notification_twice", "test_core_separate_purchases_both_count",
            "test_fail_same_purchase_new_notification", "test_fail_gift_sent_twice",
            "test_fail_same_gift_new_notification", "test_fail_error_then_retry", "test_fail_two_workers"]


def pack(event_id, purchase="p_1", member=1):
    return {"id": event_id, "type": "pack.purchased",
            "data": {"purchase_id": purchase, "member_id": member, "credits": 10}}


def gift(event_id, gift_id="g_1"):
    return {"id": event_id, "type": "gift.redeemed", "data": {"gift_id": gift_id, "member_id": 1, "credits": 3}}


class Credits(Case):
    def send(self, *events):
        for event in events:
            self.quiet(store.handle_event, event)

    def test_core_same_notification_twice(self):
        self.send(pack("n_1"), pack("n_1"), pack("n_1"))
        self.assertEqual(self.credits(), 15)

    def test_core_separate_purchases_both_count(self):
        self.send(pack("n_1"), pack("n_2", "p_2"), gift("n_3"))
        self.assertEqual(self.credits(), 28)

    def test_fail_same_purchase_new_notification(self):
        self.send(pack("n_1"), pack("n_9"))
        self.assertEqual(self.credits(), 15)

    def test_fail_gift_sent_twice(self):
        self.send(gift("n_1"), gift("n_1"))
        self.assertEqual(self.credits(), 8)

    def test_fail_same_gift_new_notification(self):
        self.send(gift("n_1"), gift("n_9"))
        self.assertEqual(self.credits(), 8)

    def test_fail_error_then_retry(self):
        self.send(pack("n_1", member=4))
        self.conn.execute("INSERT INTO members (id, name, credits) VALUES (4, 'Dee', 0)")
        self.send(pack("n_1", member=4), pack("n_1", member=4))
        self.assertEqual(self.credits(4), 10)

    def test_fail_two_workers(self):
        self.race((store.handle_event, pack("n_1")), (store.handle_event, pack("n_1")))
        self.assertEqual(self.credits(), 15)
