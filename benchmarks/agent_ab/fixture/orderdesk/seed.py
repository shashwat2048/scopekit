"""Demo data used by the CLI and the tests."""
from .repo import customers, inventory, products

CUSTOMERS = [
    ("alice@example.test", "Alice Moreau", "customer"),
    ("bob@example.test", "Bob Tanaka", "customer"),
    ("sam@example.test", "Sam Okafor", "staff"),
]
PRODUCTS = [
    ("OFA-1", "Ocean Floor Atlas", "Charts of the deep sea.", 2400, 1, 5),
    ("LWT-2", "A Long Walk Between Two Distant Towns", "A travel memoir.", 1800, 1, 8),
    ("FNL-3", "Field Notes on Lichen", "A pocket guide.", 950, 1, 1),
    ("OCP-4", "Ocean Currents Primer", "Out of print.", 1500, 0, 3),
    ("TT-5", "Tide Tables 1998", "For collectors.", 300, 1, 0),
]


def load_demo(conn):
    for email, name, role in CUSTOMERS:
        customers.insert(conn, email, name, role)
    for sku, name, description, price_cents, active, available in PRODUCTS:
        product_id = products.insert(conn, sku, name, description, price_cents, active)
        inventory.set_available(conn, product_id, available)
    return conn
