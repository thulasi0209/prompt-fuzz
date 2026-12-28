"""Run the web page: python app.py, then open http://127.0.0.1:8600"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import guard

PAGE = Path(__file__).parent / "static" / "index.html"
PORT = 8600


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html")
        else:
            self.send(404, {"error": "not found"})

    def do_POST(self):
        # requiring JSON stops other websites from posting here through your browser
        if self.path != "/chat" or self.headers.get("Content-Type") != "application/json":
            return self.send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 20000:
                return self.send(400, {"error": "Message is too long."})
            data = json.loads(self.rfile.read(length))
            message = str(data.get("message", "")).strip()
            if not message:
                return self.send(400, {"error": "Type a message first."})
            self.send(200, guard.chat(message, bool(data.get("guard", True))))
        except (ValueError, AttributeError):
            self.send(400, {"error": "Bad request."})
        except RuntimeError as error:
            self.send(502, {"error": str(error)})


if __name__ == "__main__":
    print(f"Open http://127.0.0.1:{PORT}  (press Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
