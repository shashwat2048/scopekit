"""Order pricing: coupons, tax and how money is shown to people."""
from .. import config
from ..errors import ValidationError

COUPONS = {
    "WELCOME10": ("percent", 10),
    "STAFF50": ("percent", 50),
    "FIVEOFF": ("fixed", 500),
}

# Sales tax in basis points (1/100 of a percent).
TAX_RATES_BP = {
    "US-CA": 725,
    "US-NY": 888,
    "US-OR": 0,
    "EU-DE": 1900,
}

SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£"}


def _round_half_up(numerator, denominator):
    return (2 * numerator + denominator) // (2 * denominator)


def apply_coupon(subtotal_cents, code):
    """Return the discount in cents. It never exceeds the subtotal."""
    if not code:
        return 0
    kind, value = COUPONS.get(code.strip().upper(), (None, None))
    if kind is None:
        raise ValidationError("Unknown coupon " + code)
    if kind == "percent":
        discount = _round_half_up(subtotal_cents * value, 100)
    else:
        discount = value
    return min(discount, subtotal_cents)


def tax_for(amount_cents, region):
    rate = TAX_RATES_BP.get(region)
    if rate is None:
        raise ValidationError("Unknown tax region " + str(region))
    return _round_half_up(amount_cents * rate, 10000)


def format_money(cents, currency=None):
    currency = currency or config.DEFAULT_CURRENCY
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    symbol = SYMBOLS.get(currency, currency + " ")
    return f"{sign}{symbol}{cents // 100:,}.{cents % 100:02d}"


def format_quote(totals, currency=None):
    rows = [("Subtotal", totals["subtotal_cents"])]
    if totals["discount_cents"]:
        rows.append(("Discount", -totals["discount_cents"]))
    rows.append(("Tax", totals["tax_cents"]))
    rows.append(("Total", totals["total_cents"]))
    return "\n".join(f"{label:<9}{format_money(cents, currency):>12}" for label, cents in rows)


def quote(lines, coupon=None, region=None):
    """Price order lines. Each line needs qty and unit_price_cents."""
    subtotal = sum(line["qty"] * line["unit_price_cents"] for line in lines)
    discount = apply_coupon(subtotal, coupon)
    tax = tax_for(subtotal - discount, region or config.DEFAULT_REGION)
    return {
        "subtotal_cents": subtotal,
        "discount_cents": discount,
        "tax_cents": tax,
        "total_cents": subtotal - discount + tax,
    }
