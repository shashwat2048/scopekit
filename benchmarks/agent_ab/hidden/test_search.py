import unittest

from orderdesk import db, seed
from orderdesk.api import dispatch
from orderdesk.services import catalog

EXPECTED = [
    "test_core_leading_and_trailing_spaces", "test_core_repeated_inner_spaces",
    "test_core_case_insensitive", "test_core_empty_query_lists_active",
    "test_core_inactive_excluded", "test_core_pagination", "test_core_api_route",
    "test_core_no_match", "test_extra_tabs_and_newlines", "test_extra_whitespace_only_query",
]


def skus(result):
    return [item["sku"] for item in result["items"]]


class Search(unittest.TestCase):
    def setUp(self):
        self.conn = seed.load_demo(db.init(db.connect()))

    def test_core_leading_and_trailing_spaces(self):
        result = catalog.search(self.conn, "  ocean floor ")
        self.assertEqual(skus(result), ["OFA-1"])
        self.assertEqual(result["total"], 1)

    def test_core_repeated_inner_spaces(self):
        result = catalog.search(self.conn, "ocean   floor")
        self.assertEqual(skus(result), ["OFA-1"])
        self.assertEqual(result["total"], 1)
        self.assertEqual(skus(catalog.search(self.conn, "long  walk")), ["LWT-2"])

    def test_core_case_insensitive(self):
        self.assertEqual(skus(catalog.search(self.conn, "LICHEN")), ["FNL-3"])

    def test_core_empty_query_lists_active(self):
        result = catalog.search(self.conn, "")
        self.assertEqual(result["total"], 4)
        self.assertEqual(sorted(skus(result)), ["FNL-3", "LWT-2", "OFA-1", "TT-5"])

    def test_core_inactive_excluded(self):
        result = catalog.search(self.conn, " ocean ")
        self.assertEqual(skus(result), ["OFA-1"])
        self.assertEqual(result["total"], 1)

    def test_core_pagination(self):
        first = catalog.search(self.conn, "", page=1, per_page=3)
        second = catalog.search(self.conn, "", page=2, per_page=3)
        self.assertEqual((len(first["items"]), len(second["items"])), (3, 1))
        self.assertEqual((first["total"], second["total"]), (4, 4))
        self.assertEqual(len(set(skus(first)) | set(skus(second))), 4)

    def test_core_api_route(self):
        status, body = dispatch(self.conn, "GET", "/products", params={"q": " tide  tables "})
        self.assertEqual(status, 200)
        self.assertEqual([item["sku"] for item in body["items"]], ["TT-5"])
        self.assertEqual(body["total"], 1)

    def test_core_no_match(self):
        result = catalog.search(self.conn, " zebra ")
        self.assertEqual((result["items"], result["total"]), ([], 0))

    def test_extra_tabs_and_newlines(self):
        self.assertEqual(skus(catalog.search(self.conn, "\tocean\n floor")), ["OFA-1"])

    def test_extra_whitespace_only_query(self):
        self.assertEqual(catalog.search(self.conn, "   ")["total"], 4)
