import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from costar_sdk import BridgeTransport, Request
from costar_sdk.errors import AccessRefused, ValidationError


class FakeBridge:
    requests = []

    @classmethod
    def reset(cls):
        cls.requests = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        FakeBridge.requests.append({
            "path": self.path,
            "token": self.headers.get("X-Api-Token"),
            "body": body,
        })
        if self.path == "/web/refresh":
            return self._send(200, {"ok": True})
        if self.path == "/web":
            if body.get("path") == "/home/api/v1/search/properties/count":
                return self._send(200, {"status": 200, "data": {"PropertyCount": 5}})
            return self._send(200, {"status": 403, "data": {"message": "no"}})
        return self._send(404, {"error": "not found"})


class BridgeTransportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever,
                                      kwargs={"poll_interval": 0.01}, daemon=True)
        cls.thread.start()
        cls.url = "http://127.0.0.1:%d" % cls.httpd.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def setUp(self):
        FakeBridge.reset()

    def test_refresh_once_then_request(self):
        transport = BridgeTransport(self.url, token="tok")
        response = transport.request(Request(
            "POST", "/home/api/v1/search/properties/count", {"criteria": {}},
        ))
        self.assertEqual(response.status, 200)
        self.assertEqual(response.data["PropertyCount"], 5)
        self.assertEqual([r["path"] for r in FakeBridge.requests], ["/web/refresh", "/web"])
        self.assertTrue(all(r["token"] == "tok" for r in FakeBridge.requests))
        self.assertEqual(FakeBridge.requests[1]["body"]["method"], "POST")
        self.assertEqual(FakeBridge.requests[1]["body"]["path"],
                         "/home/api/v1/search/properties/count")
        transport.request(Request("POST", "/home/api/v1/search/properties/count", {"criteria": {}}))
        self.assertEqual(len(FakeBridge.requests), 3)

    def test_403_raises_access_refused(self):
        transport = BridgeTransport(self.url, auto_refresh=False)
        response = transport.request(Request("GET", "/home/api/v1/search/properties/list"))
        self.assertEqual(response.status, 403)
        with self.assertRaises(AccessRefused):
            response.raise_for_status()

    def test_non_web_path_is_rejected(self):
        with self.assertRaises(ValidationError):
            BridgeTransport(self.url, auto_refresh=False).request(Request("GET", "/bff2/property/search/count"))


if __name__ == "__main__":
    unittest.main()
