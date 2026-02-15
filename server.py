import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from generator import generate_questions
from version import APP_VERSION


BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"


def _safe_public_path(url_path: str) -> Path:
    clean = url_path.split("?", 1)[0].split("#", 1)[0]
    if clean == "/" or clean == "":
        clean = "/index.html"
    clean = clean.lstrip("/")
    candidate = (PUBLIC_DIR / clean).resolve()
    if PUBLIC_DIR not in candidate.parents and candidate != PUBLIC_DIR:
        raise ValueError("path traversal")
    return candidate


class Handler(BaseHTTPRequestHandler):
    server_version = f"CCNAPractice/{APP_VERSION}"

    def _json(self, code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/healthz":
            return self._json(200, {"ok": True, "version": APP_VERSION})
        if self.path == "/api/version":
            return self._json(200, {"version": APP_VERSION})

        try:
            file_path = _safe_public_path(self.path)
        except ValueError:
            return self._json(400, {"error": "bad path"})

        if not file_path.exists() or not file_path.is_file():
            return self._json(404, {"error": "not found"})

        ctype, _ = mimetypes.guess_type(str(file_path))
        if not ctype:
            ctype = "application/octet-stream"

        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8" if ctype.startswith("text/") else ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/api/questions":
            return self._json(404, {"error": "not found"})

        length = self.headers.get("Content-Length")
        try:
            n = int(length) if length else 0
        except ValueError:
            return self._json(400, {"error": "invalid Content-Length"})

        raw = self.rfile.read(n) if n > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            return self._json(400, {"error": "invalid JSON"})

        count = body.get("count", 50)
        seed = body.get("seed", None)
        start_id = body.get("startId", 1)
        domains = body.get("domains", None)
        difficulties = body.get("difficulties", None)
        order = body.get("order", "sorted")

        try:
            count = int(count)
            start_id = int(start_id)
        except Exception:
            return self._json(400, {"error": "count and startId must be integers"})

        if count < 1 or count > 2000:
            return self._json(400, {"error": "count must be between 1 and 2000"})
        if start_id < 1 or start_id > 1_000_000:
            return self._json(400, {"error": "startId must be between 1 and 1000000"})

        if order not in ("sorted", "random"):
            return self._json(400, {"error": "order must be 'sorted' or 'random'"})

        if domains is not None and not isinstance(domains, list):
            return self._json(400, {"error": "domains must be an array of strings"})
        if difficulties is not None and not isinstance(difficulties, list):
            return self._json(400, {"error": "difficulties must be an array of strings"})

        try:
            questions = generate_questions(
                count=count,
                seed=seed,
                start_id=start_id,
                domains=domains,
                difficulties=difficulties,
                order=order,
            )
        except ValueError as e:
            return self._json(400, {"error": str(e)})
        except Exception:
            return self._json(500, {"error": "failed to generate questions"})

        data = json.dumps(questions).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args):
        # Quiet by default; uncomment for debugging.
        if os.environ.get("CCNA_APP_LOG") == "1":
            super().log_message(fmt, *args)


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "3000"))
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"CCNA Practice Web App v{APP_VERSION} running at http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
