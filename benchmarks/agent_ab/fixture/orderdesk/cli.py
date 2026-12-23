"""Small command line entry point: python3 -m orderdesk.cli demo"""
import sys

from . import db, seed
from .services import catalog, pricing


def demo():
    conn = seed.load_demo(db.init(db.connect()))
    for item in catalog.search(conn, "ocean")["items"]:
        print(item["sku"], item["name"], pricing.format_money(item["price_cents"]))
    totals = pricing.quote([{"qty": 2, "unit_price_cents": 2400}], "WELCOME10")
    print(pricing.format_quote(totals))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["demo"]:
        demo()
        return 0
    print("usage: python3 -m orderdesk.cli demo")
    return 2


if __name__ == "__main__":
    sys.exit(main())
