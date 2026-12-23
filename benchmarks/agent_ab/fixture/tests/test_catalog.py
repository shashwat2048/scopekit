import unittest

from orderdesk.errors import NotFound
from orderdesk.services import catalog
from tests.helpers import demo_db


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.conn = demo_db()

    def test_search_is_case_insensitive(self):
        result = catalog.search(self.conn, "OCEAN")
        self.assertEqual([item["sku"] for item in result["items"]], ["OFA-1"])
        self.assertEqual(result["total"], 1)

    def test_empty_query_lists_active_products(self):
        self.assertEqual(catalog.search(self.conn)["total"], 4)

    def test_inactive_product_is_hidden(self):
        with self.assertRaises(NotFound):
            catalog.get_product(self.conn, 4)


if __name__ == "__main__":
    unittest.main()
