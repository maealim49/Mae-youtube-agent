import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import generator
import agent_pipeline


ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
MAX_BODY_SIZE = 64 * 1024


def load_env(path=ROOT / ".env"):
    """Load simple KEY=VALUE entries without overwriting existing environment values."""
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        key, separator, value = line.partition("=")
        if not separator or not key.strip():
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        os.environ.setdefault(key.strip(), value)


def settings_from_env():
    return {
        "AI_PROVIDER": os.environ.get("AI_PROVIDER", "template"),
        "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY", ""),
        "OPENAI_MODEL": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
    }


def make_handler(config):
    class Handler(BaseHTTPRequestHandler):
        server_version = "MAEYouTubeAgent/1.0"

        def _headers(self, status, content_type, length):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(length))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'")
            self.end_headers()

        def _send(self, status, body, content_type="application/json; charset=utf-8"):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False)
            if isinstance(body, str):
                body = body.encode("utf-8")
            self._headers(status, content_type, len(body))
            self.wfile.write(body)

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/":
                target = STATIC / "index.html"
            elif path in ("/app.js", "/styles.css", "/manifest.webmanifest"):
                target = STATIC / path.lstrip("/")
            else:
                self._send(404, "Not found", "text/plain; charset=utf-8")
                return
            try:
                data = target.read_bytes()
            except OSError:
                self._send(404, "Not found", "text/plain; charset=utf-8")
                return
            content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if content_type.startswith("text/") or content_type in ("application/javascript", "application/manifest+json"):
                content_type += "; charset=utf-8"
            self._send(200, data, content_type)

        def do_POST(self):
            path = urlparse(self.path).path
            if path not in ("/api/ideas", "/api/generate"):
                self._send(404, {"error": "Bu uç nokta bulunamadı."})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send(400, {"error": "Geçersiz içerik uzunluğu."})
                return
            if length <= 0 or length > MAX_BODY_SIZE:
                self._send(413 if length > MAX_BODY_SIZE else 400, {"error": "İstek gövdesi boş veya izin verilen boyutu aşıyor."})
                return
            try:
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("İstek gövdesi JSON nesnesi olmalı.")
                if path == "/api/ideas":
                    result = generator.generate_ideas_for_provider(payload, config)
                else:
                    result = agent_pipeline.run_episode_workflow(payload, config)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
                self._send(400, {"error": str(error) or "Geçersiz JSON isteği."})
                return
            except RuntimeError as error:
                self._send(502, {"error": str(error)})
                return
            self._send(200, result)

        def log_message(self, _format, *_args):
            return

    return Handler


def main():
    load_env()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), make_handler(settings_from_env()))
    print(f"MAE YouTube Ajanı hazır: http://localhost:{port} (Android telefondan bilgisayarın yerel IP adresi:{port})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatılıyor...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
