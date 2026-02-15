import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import server as app


def _post_json(url: str, payload: dict):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    return urllib.request.urlopen(req, timeout=5)


class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()

    def test_healthz(self):
        data = urllib.request.urlopen(f"http://127.0.0.1:{self.port}/healthz", timeout=5).read()
        decoded = json.loads(data.decode("utf-8"))
        self.assertEqual(decoded.get("ok"), True)
        self.assertTrue(isinstance(decoded.get("version"), str) and len(decoded.get("version")) > 0)

    def test_static_index(self):
        html = urllib.request.urlopen(f"http://127.0.0.1:{self.port}/", timeout=5).read().decode("utf-8", errors="replace")
        self.assertIn("CCNA Practice Question Generator", html)
        self.assertIn("id=\"mode\"", html)
        self.assertNotIn("Output JSON", html)

    def test_questions_api_success(self):
        res = _post_json(
            f"http://127.0.0.1:{self.port}/api/questions",
            {
                "count": 7,
                "seed": "srv1",
                "startId": 3,
                "domains": ["Network Access"],
                "difficulties": ["hard"],
                "order": "random",
            },
        )
        body = res.read().decode("utf-8")
        data = json.loads(body)
        self.assertEqual(len(data), 7)
        self.assertEqual(data[0]["id"], 3)
        self.assertTrue(all(q["category"] == "Network Access" for q in data))
        self.assertTrue(all(q["difficulty"] == "hard" for q in data))

    def test_questions_api_validation(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            _post_json(f"http://127.0.0.1:{self.port}/api/questions", {"count": 2001})
        self.assertEqual(ctx.exception.code, 400)

        with self.assertRaises(urllib.error.HTTPError) as ctx2:
            _post_json(f"http://127.0.0.1:{self.port}/api/questions", {"count": 5, "order": "nope"})
        self.assertEqual(ctx2.exception.code, 400)
