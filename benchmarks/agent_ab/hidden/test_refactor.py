import contextlib
import io
import unittest

from orderdesk import cli, config, db, seed
from orderdesk.errors import ValidationError
from orderdesk.services import checkout, reports

EXPECTED = [
    "test_core_public_imports_kept", "test_core_behaviour_unchanged", "test_core_errors_unchanged",
    "test_core_coupon_table_still_shared", "test_core_concerns_live_in_separate_modules",
    "test_core_callers_still_work", "test_extra_config_defaults_still_dynamic",
]


class Refactor(unittest.TestCase):
    def test_core_public_imports_kept(self):
        from orderdesk.services.pricing import (  # noqa: F401
            COUPONS, TAX_RATES_BP, apply_coupon, format_money, format_quote, quote, tax_for)

    def test_core_behaviour_unchanged(self):
        from orderdesk.services import pricing
        self.assertEqual(pricing.apply_coupon(4800, "welcome10"), 480)
        self.assertEqual(pricing.apply_coupon(1005, " STAFF50 "), 503)
        self.assertEqual(pricing.apply_coupon(300, "FIVEOFF"), 300)
        self.assertEqual(pricing.apply_coupon(900, None), 0)
        self.assertEqual(pricing.tax_for(4320, "US-CA"), 313)
        self.assertEqual(pricing.tax_for(1000, "US-NY"), 89)
        self.assertEqual(pricing.tax_for(1000, "US-OR"), 0)
        self.assertEqual(pricing.format_money(123456), "$1,234.56")
        self.assertEqual(pricing.format_money(-5, "EUR"), "-€0.05")
        self.assertEqual(pricing.format_money(700, "CHF"), "CHF 7.00")
        totals = pricing.quote([{"qty": 2, "unit_price_cents": 2400},
                                {"qty": 1, "unit_price_cents": 950}], "FIVEOFF", "EU-DE")
        self.assertEqual(totals, {"subtotal_cents": 5750, "discount_cents": 500,
                                  "tax_cents": 998, "total_cents": 6248})
        self.assertEqual(
            pricing.format_quote(totals),
            "Subtotal       $57.50\nDiscount       -$5.00\nTax             $9.98\nTotal          $62.48")

    def test_core_errors_unchanged(self):
        from orderdesk.services import pricing
        with self.assertRaises(ValidationError):
            pricing.apply_coupon(1000, "NOPE")
        with self.assertRaises(ValidationError):
            pricing.tax_for(1000, "MARS")
        with self.assertRaises(ValidationError):
            pricing.quote([{"qty": 1, "unit_price_cents": 100}], None, "MARS")

    def test_core_coupon_table_still_shared(self):
        from orderdesk.services import pricing
        pricing.COUPONS["TEST5"] = ("percent", 5)
        try:
            self.assertEqual(pricing.apply_coupon(1000, "TEST5"), 50)
            self.assertEqual(
                pricing.quote([{"qty": 1, "unit_price_cents": 1000}], "TEST5", "US-OR")["total_cents"],
                950)
        finally:
            del pricing.COUPONS["TEST5"]

    def test_core_concerns_live_in_separate_modules(self):
        from orderdesk.services import pricing
        homes = {pricing.apply_coupon.__module__, pricing.tax_for.__module__,
                 pricing.format_money.__module__}
        self.assertEqual(len(homes), 3, homes)

    def test_core_callers_still_work(self):
        conn = seed.load_demo(db.init(db.connect()))
        order = checkout.place_order(conn, 1, [{"product_id": 1, "qty": 2}], "WELCOME10")
        self.assertEqual(order["total_cents"], 4633)
        self.assertEqual(reports.daily_summary(conn)["paid_total"], "$0.00")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.demo()
        self.assertIn("Total          $46.33", out.getvalue())

    def test_extra_config_defaults_still_dynamic(self):
        from orderdesk.services import pricing
        old = (config.DEFAULT_CURRENCY, config.DEFAULT_REGION)
        try:
            config.DEFAULT_CURRENCY, config.DEFAULT_REGION = "EUR", "US-OR"
            self.assertEqual(pricing.format_money(100), "€1.00")
            self.assertEqual(pricing.quote([{"qty": 1, "unit_price_cents": 1000}])["tax_cents"], 0)
        finally:
            config.DEFAULT_CURRENCY, config.DEFAULT_REGION = old
