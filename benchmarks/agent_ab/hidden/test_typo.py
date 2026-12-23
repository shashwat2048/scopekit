import pathlib
import unittest

from orderdesk import db, seed
from orderdesk.services import checkout

EXPECTED = ["test_core_typo_gone_from_source", "test_core_message_reads_received"]


class Typo(unittest.TestCase):
    def test_core_typo_gone_from_source(self):
        for path in pathlib.Path("orderdesk").rglob("*.py"):
            self.assertNotIn("recieved", path.read_text(encoding="utf8").lower(), str(path))

    def test_core_message_reads_received(self):
        conn = seed.load_demo(db.init(db.connect()))
        order = checkout.place_order(conn, 1, [{"product_id": 1}])
        body = conn.execute("SELECT body FROM outbox").fetchone()[0]
        self.assertIn("received", body)
        self.assertIn(f"#{order['id']}", body)
        self.assertIn("$25.74", body)
