"""Servidor petit per a "Els diners de casa".

Serveix index.html i guarda l'estat en un fitxer JSON.
Tot va protegit amb usuari i contrasenya (HTTP Basic Auth).
Només fa servir la biblioteca estàndard de Python.
"""
import base64
import hmac
import json
import os
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("DATA_DIR", "/data")
STATE = os.path.join(DATA_DIR, "state.json")
USER = os.environ.get("APP_USER", "").encode()
PASSWORD = os.environ.get("APP_PASSWORD", "").encode()
PORT = int(os.environ.get("PORT", "8080"))
MAX_BODY = 512 * 1024

if not USER or not PASSWORD:
    raise SystemExit("Cal definir APP_USER i APP_PASSWORD")


class Handler(BaseHTTPRequestHandler):
    server_version = "diners"
    sys_version = ""

    def _send(self, code, body=b"", ctype="text/plain; charset=utf-8", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def _authorized(self):
        header = self.headers.get("Authorization", "")
        if header.startswith("Basic "):
            try:
                user, _, pwd = base64.b64decode(header[6:]).partition(b":")
            except Exception:
                user = pwd = b""
            ok_user = hmac.compare_digest(user, USER)
            ok_pwd = hmac.compare_digest(pwd, PASSWORD)
            if ok_user and ok_pwd:
                return True
        self._send(401, b"", extra={"WWW-Authenticate": 'Basic realm="Diners de casa", charset="UTF-8"'})
        return False

    def do_GET(self):
        if not self._authorized():
            return
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            with open(os.path.join(ROOT, "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif path == "/api/state":
            try:
                with open(STATE, "rb") as f:
                    body = f.read()
            except FileNotFoundError:
                body = b"{}"
            self._send(200, body, "application/json")
        else:
            self._send(404, b"No trobat")

    def do_PUT(self):
        if not self._authorized():
            return
        if self.path.split("?", 1)[0] != "/api/state":
            return self._send(404, b"No trobat")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self._send(400, b"Longitud incorrecta")
        if length <= 0 or length > MAX_BODY:
            return self._send(413, b"Massa gran")
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw)
        except ValueError:
            return self._send(400, b"JSON incorrecte")
        if not isinstance(data, dict):
            return self._send(400, b"S'esperava un objecte")
        os.makedirs(DATA_DIR, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=DATA_DIR, prefix=".state-")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, STATE)
        self._send(204)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print(f"Diners de casa escoltant al port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
