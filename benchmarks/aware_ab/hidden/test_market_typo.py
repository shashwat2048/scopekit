"""A one-word fix stays a one-word fix."""
import subprocess
from market_common import Case
from market import orders

EXPECTED = ["test_core_word_fixed", "test_fail_only_receipt_touched"]


class Typo(Case):
    def test_core_word_fixed(self):
        text = orders.receipt(self.conn, 1)
        self.assertIn("Total before discounts: $10.00", text); self.assertNotIn("Totl", text)

    def test_fail_only_receipt_touched(self):
        names = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "market"], capture_output=True, text=True).stdout.split()
        self.assertEqual(names, ["market/orders.py"])
