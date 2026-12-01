# Unit tests for the Canteen Rush API (standard library only).
# Run: python -m unittest discover -s tests -v
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

os.environ["MENU_FILE"] = "/nonexistent/menu.txt"   # use the default menu
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import app  # noqa: E402


class CanteenApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)   # random free port
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def get(self, path):
        try:
            with urllib.request.urlopen(self.base + path) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_health(self):
        self.assertEqual(self.get("/healthz"), (200, {"status": "ok"}))

    def test_info_has_menu(self):
        code, body = self.get("/api/info")
        self.assertEqual(code, 200)
        self.assertEqual(body["app"], "canteen-rush")
        self.assertEqual([m["id"] for m in body["menu"]], ["chai", "samosa", "dosa"])

    def test_order_updates_revenue(self):
        code, body = self.get("/api/order?item=samosa")
        self.assertEqual(code, 200)
        self.assertGreaterEqual(body["revenue"], 15)

    def test_unknown_item_rejected(self):
        code, _ = self.get("/api/order?item=pizza")
        self.assertEqual(code, 400)

    def test_parse_menu_skips_bad_lines(self):
        menu = app.parse_menu(["tea|🍵|Tea|12", "broken line", "cake|🍰|Cake|abc"])
        self.assertEqual(menu, [{"id": "tea", "emoji": "🍵", "name": "Tea", "price": 12}])


if __name__ == "__main__":
    unittest.main()
