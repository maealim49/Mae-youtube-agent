import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

import app


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.make_handler({"AI_PROVIDER": "template"}))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, method, path, payload=None):
        connection = HTTPConnection("127.0.0.1", self.port)
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        headers = {"Content-Type": "application/json"} if body else {}
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        data = response.read()
        status = response.status
        connection.close()
        return status, data

    def test_serves_mobile_app_and_headers(self):
        status, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("lang=\"tr\"".encode(), body)

    def test_generate_endpoint_returns_package(self):
        status, body = self.request("POST", "/api/generate", {"concept": "Yeni bir keşif"})
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(len(data["scenes"]), 6)
        self.assertIn("youtube", data["social"])

    def test_invalid_json_is_reported(self):
        connection = HTTPConnection("127.0.0.1", self.port)
        connection.request("POST", "/api/generate", body=b"{", headers={"Content-Length": "1"})
        response = connection.getresponse()
        self.assertEqual(response.status, 400)
        connection.close()


if __name__ == "__main__":
    unittest.main()
