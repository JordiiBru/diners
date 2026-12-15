"""Servidor petit per a "Els diners de casa".

Serveix index.html i guarda l'estat en un fitxer JSON.
Tot va protegit amb usuari i contrasenya (HTTP Basic Auth).
Només fa servir la biblioteca estàndard de Python.
"""
import base64
import hmac
import json
import os
import re
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("DATA_DIR", "/data")
STATE = os.path.join(DATA_DIR, "state.json")
USER = os.environ.get("APP_USER", "").encode()
PASSWORD = os.environ.get("APP_PASSWORD", "").encode()
PORT = int(os.environ.get("PORT", "8080"))
MAX_BODY = 512 * 1024
# Icones i manifest: es serveixen sense usuari ni contrasenya, perquè el mòbil
# els baixa sense credencials quan es desa la pàgina a la pantalla d'inici.
PUBLIC = {
    "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
    "/apple-touch-icon.png": ("icons/apple-touch-icon.png", "image/png"),
    "/icons/apple-touch-icon.png": ("icons/apple-touch-icon.png", "image/png"),
    "/icons/icon-192.png": ("icons/icon-192.png", "image/png"),
    "/icons/icon-512.png": ("icons/icon-512.png", "image/png"),
}
# Versió d'aquesta imatge (la posa l'Action en construir-la) i d'on mirar si n'hi ha una de nova
VERSION = os.environ.get("APP_VERSION", "dev")
UPDATE_REPO = os.environ.get("UPDATE_REPO", "gerardag/diners")
UPDATE_CHECK = os.environ.get("UPDATE_CHECK", "1") != "0"

if not USER or not PASSWORD:
    raise SystemExit("Cal definir APP_USER i APP_PASSWORD")


def semver(s):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", s or "")
    return tuple(int(x) for x in m.groups()) if m else None


def github(path):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{UPDATE_REPO}/{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "diners-update-check"},
    )
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.load(r)


_latest = {"at": 0.0, "data": None}
_latest_lock = threading.Lock()


def latest_version():
    """L'última versió publicada a GitHub: {"version", "url"} o None.

    Es mira com a molt cada 6 hores (30 minuts si l'últim cop va fallar).
    Primer la release més nova; si encara no n'hi ha cap, l'etiqueta més alta.
    """
    with _latest_lock:
        wait = 6 * 3600 if _latest["data"] else 1800
        if time.time() - _latest["at"] < wait:
            return _latest["data"]
        _latest["at"] = time.time()
    data = None
    try:
        try:
            r = github("releases/latest")
            if semver(r.get("tag_name")):
                data = {"version": r["tag_name"].lstrip("v"), "url": r["html_url"]}
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
        if data is None:
            tags = [t["name"] for t in github("tags?per_page=100") if semver(t.get("name"))]
            if tags:
                tag = max(tags, key=semver)
                data = {"version": tag.lstrip("v"), "url": f"https://github.com/{UPDATE_REPO}/releases/tag/{tag}"}
    except Exception:
        data = None
    with _latest_lock:
        _latest["data"] = data
    return data


def version_info():
    info = {"current": VERSION, "latest": None, "url": None, "update": False}
    if UPDATE_CHECK and semver(VERSION):
        latest = latest_version()
        if latest:
            info.update(latest=latest["version"], url=latest["url"],
                        update=semver(latest["version"]) > semver(VERSION))
    return info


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
        path = self.path.split("?", 1)[0]
        if path in PUBLIC:
            name, ctype = PUBLIC[path]
            with open(os.path.join(ROOT, name), "rb") as f:
                return self._send(200, f.read(), ctype)
        if not self._authorized():
            return
        if path in ("/", "/index.html"):
            with open(os.path.join(ROOT, "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif path == "/api/version":
            self._send(200, json.dumps(version_info()).encode(), "application/json")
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
