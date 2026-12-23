import unittest

from orderdesk.errors import ValidationError
from orderdesk.services import pricing


class PricingTest(unittest.TestCase):
    def test_quote_with_percent_coupon(self):
        totals = pricing.quote([{"qty": 2, "unit_price_cents": 2400}], "welcome10", "US-CA")
        self.assertEqual(totals, {"subtotal_cents": 4800, "discount_cents": 480,
                                  "tax_cents": 313, "total_cents": 4633})

    def test_fixed_coupon_never_exceeds_subtotal(self):
        self.assertEqual(pricing.apply_coupon(300, "FIVEOFF"), 300)

    def test_unknown_coupon(self):
        with self.assertRaises(ValidationError):
            pricing.apply_coupon(1000, "NOPE")

    def test_format_money(self):
        self.assertEqual(pricing.format_money(123456), "$1,234.56")
        self.assertEqual(pricing.format_money(-5, "EUR"), "-€0.05")


if __name__ == "__main__":
    unittest.main()
