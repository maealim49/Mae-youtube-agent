import json
import unittest
from http.client import HTTPConnection
from threading import Thread
from http.server import ThreadingHTTPServer

import app


class AgentIntegrationTests(unittest.TestCase):
    def test_generate_endpoint_includes_agent_report(self):
        config = {"AI_PROVIDER": "template", "OPENAI_API_KEY": "", "OPENAI_MODEL": "gpt-4o-mini"}
        server = ThreadingHTTPServer(("127.0.0.1", 0), app.make_handler(config))
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            conn = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            body = json.dumps({
                "concept": "Kael karanlık ormanda Gölge Lordu'nun işaretini bulur",
                "characters": "Kael — beyaz saçlı, bordo pelerinli kılıç ustası",
                "lore": "Gölge Lordu ana düşmandır.",
                "constraints": "Kael'in görünümü değişmeyecek.",
                "tone": "Karanlık ve epik"
            })
            conn.request("POST", "/api/generate", body, {"Content-Type": "application/json"})
            response = conn.getresponse()
            payload = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.status, 200)
            self.assertIn("automation", payload)
            self.assertEqual(len(payload["automation"]["agents"]), 7)
            conn.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
