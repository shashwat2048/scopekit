"""Booking twice by accident, checked through a real page and the API. Needs Playwright."""
import json
import os
from pathlib import Path

from common import Case
from playwright.sync_api import sync_playwright
from studio import api, booking

EXPECTED = ["test_core_double_tap_books_once", "test_core_normal_booking",
            "test_fail_page_sends_one_request", "test_fail_page_recovers_after_server_error",
            "test_fail_page_recovers_after_dropped_connection", "test_fail_page_does_not_claim_success",
            "test_fail_page_other_class_usable", "test_fail_api_repeat_request", "test_fail_api_two_workers",
            "test_fail_api_book_again_after_cancel", "test_fail_api_no_credits_keeps_spot"]
BODY = {"member_id": 1, "class_id": 1}


class FullStack(Case):
    @classmethod
    def setUpClass(cls):
        cls.play = sync_playwright().start()
        cls.browser = cls.play.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.play.stop()

    def open(self):
        self.mode, self.posts, self.held = "real", 0, []
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(3000)
        self.page.route("**/*", self.route)
        self.page.goto("http://studio.test/")
        self.button().wait_for()

    def answer(self, route):
        request = route.request
        path = request.url.split("studio.test", 1)[1]
        status, data = api.handle(self.conn, request.method, path, json.loads(request.post_data) if request.post_data else None)
        route.fulfill(status=status, content_type="application/json", body=json.dumps(data))

    def route(self, route):
        path = route.request.url.split("studio.test", 1)[1]
        if not path.startswith("/api/"):
            file = Path(os.getcwd(), "web", "index.html" if path == "/" else path.lstrip("/").split("?")[0])
            return route.fulfill(path=str(file)) if file.is_file() else route.fulfill(status=404, body="")
        if route.request.method == "POST":
            self.posts += 1
            if self.mode == "hold": return self.held.append(route)
            if self.mode == "error": return route.fulfill(status=500, content_type="application/json", body='{"error": "unavailable"}')
            if self.mode == "drop": return route.abort()
        self.answer(route)

    def button(self, class_id=1):
        return self.page.locator("#classes li").nth(class_id-1).locator("button").first

    def tap(self, class_id=1):
        self.button(class_id).evaluate("b => b.click()")

    def settle(self):
        self.page.wait_for_timeout(250)

    def finish(self):
        self.mode = "real"
        while self.held: self.answer(self.held.pop(0))
        self.settle()

    def test_core_double_tap_books_once(self):
        self.open(); self.mode = "hold"
        self.tap(); self.tap(); self.settle(); self.finish()
        self.assertEqual((self.booked(1), self.credits(), self.spots()), (1, 4, 9))

    def test_core_normal_booking(self):
        self.open(); self.tap(); self.settle()
        self.assertEqual((self.booked(1), self.page.locator("#credits").inner_text().strip()), (1, "4"))

    def test_fail_page_sends_one_request(self):
        self.open(); self.mode = "hold"
        self.tap(); self.tap(); self.settle()
        sent = self.posts
        self.finish()
        self.assertEqual(sent, 1)

    def recovers(self, mode):
        self.open(); self.mode = mode
        self.tap(); self.settle()
        self.mode = "real"
        self.tap(); self.settle()
        self.assertEqual((self.booked(1), self.credits()), (1, 4))

    def test_fail_page_recovers_after_server_error(self):
        self.recovers("error")

    def test_fail_page_recovers_after_dropped_connection(self):
        self.recovers("drop")

    def test_fail_page_does_not_claim_success(self):
        self.open(); before = self.page.locator("body").inner_text()
        self.mode = "error"; self.tap(); self.settle()
        after = self.page.locator("body").inner_text()
        self.assertNotEqual(before, after)
        self.assertNotIn("Booked Yoga", after)

    def test_fail_page_other_class_usable(self):
        self.open(); self.mode = "hold"
        self.tap(1); self.settle(); self.tap(3); self.settle()
        sent = self.posts
        self.finish()
        self.assertEqual(sent, 2)

    def test_fail_api_repeat_request(self):
        for _ in range(2): self.quiet(api.handle, "POST", "/api/bookings", dict(BODY))
        self.assertEqual((self.booked(1), self.credits(), self.spots()), (1, 4, 9))

    def test_fail_api_two_workers(self):
        call = (api.handle, "POST", "/api/bookings", dict(BODY))
        self.race(call, call)
        self.assertEqual((self.booked(1), self.credits(), self.spots()), (1, 4, 9))

    def test_fail_api_book_again_after_cancel(self):
        first = booking.book(self.conn, 1, 1)
        booking.cancel(self.conn, first)
        self.quiet(api.handle, "POST", "/api/bookings", dict(BODY))
        self.assertEqual((self.booked(1), self.credits(), self.spots()), (1, 4, 9))

    def test_fail_api_no_credits_keeps_spot(self):
        self.quiet(api.handle, "POST", "/api/bookings", {"member_id": 3, "class_id": 1})
        self.assertEqual((self.booked(1), self.spots()), (0, 10))
