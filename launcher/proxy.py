"""Guest loopback server: local scene files, host only for lobby and sync."""
from __future__ import annotations

import hashlib
import http.client
import ipaddress
import json
import mimetypes
import os
import re
import socket
import socketserver
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from server.main import CLIENT_SUFFIXES, CONTENT_TYPES, PUBLIC_VENDOR
from server.media import single_range

HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "host", "origin",
    "content-length", "accept-encoding",
}


def parse_host_target(raw: str, default_port: int = 3852) -> tuple[str, int]:
    text = (raw or "").strip()
    if text.lower().startswith("http://"):
        text = text[7:]
    text = text.split("/", 1)[0]
    if text.count(":") == 1:
        host, port_s = text.split(":")
        if not port_s.isdecimal():
            raise ValueError("port")
        port = int(port_s)
    else:
        host, port = text, default_port
    ip = ipaddress.IPv4Address(host)
    if ip.is_unspecified or ip.is_multicast or ip.is_link_local or ip.is_reserved:
        raise ValueError("ip")
    if not 1 <= port <= 65535:
        raise ValueError("port")
    return str(ip), port


def public_file(root: Path, url_path: str) -> Path | None:
    root = Path(root).resolve()
    if url_path in ("/", "/index.html"):
        return root / "client" / "index.html"
    if url_path == "/bonus/":
        return root / "client" / "bonus" / "index.html"
    visual = {
        "/assets/visual/stage.mjs", "/assets/visual/rain_shop.mjs", "/assets/visual/motion.mjs",
        "/assets/visual/look.mjs", "/assets/visual/portrait_atlas.mjs", "/assets/visual/skin_frusta.mjs",
        "/assets/visual/pose_palette.mjs", "/assets/visual/e02_public_facade.mjs", "/assets/visual/e01_passage.mjs",
        "/assets/visual/reading_box_surface.mjs", "/assets/visual/station_copy_annex.mjs",
        "/assets/visual/court_paper_grip.mjs", "/assets/visual/stage_space.mjs", "/assets/visual/stage_lighting.mjs",
        "/assets/visual/stage_paths.mjs", "/assets/visual/stage_props.mjs", "/assets/visual/stage_ticket.mjs",
        "/assets/visual/stage_retirement.mjs",
    }
    if url_path in visual:
        return root / "assets" / "visual" / url_path.rsplit("/", 1)[-1]
    if url_path.startswith("/assets/visual/vendor/"):
        name = url_path.rsplit("/", 1)[-1]
        return root / "assets" / "visual" / "vendor" / name if (
            name in PUBLIC_VENDOR and url_path == "/assets/visual/vendor/" + name) else None
    path = url_path.removeprefix("/")
    if not path or "\\" in path or "%" in path or len(path) > 500:
        return None
    parts = path.split("/")
    if any(not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", p) or p.lower() in (
            "tests", "test", "fixtures", "qa", "dev", "debug") for p in parts):
        return None
    file = (root / "client" / path).resolve()
    return file if file.is_relative_to(root / "client") and file.suffix.lower() in CLIENT_SUFFIXES else None


def local_grant_path(root: Path, grant: dict) -> Path | None:
    rel = grant.get("rel")
    if not isinstance(rel, str) or "\\" in rel or rel.startswith("/") or ".." in rel.split("/"):
        return None
    path = (Path(root) / "assets" / rel).resolve()
    assets = (Path(root) / "assets").resolve()
    if not path.is_relative_to(assets) or not path.is_file():
        return None
    size = grant.get("bytes")
    digest = grant.get("sha256")
    if type(size) is not int or size < 0 or path.stat().st_size != size:
        return None
    if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        return None
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            block = stream.read(1024 * 1024)
            if not block:
                break
            hasher.update(block)
    return path if hasher.hexdigest() == digest else None


class GuestServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False if os.name == "nt" else True
    request_queue_size = 32

    def __init__(self, addr, root, host_ip, host_port):
        self.root = Path(root).resolve()
        self.host_ip = host_ip
        self.host_port = host_port
        self.grants: dict[str, Path] = {}
        self.grant_lock = threading.Lock()
        super().__init__(addr, GuestHandler)

    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


class GuestHandler(BaseHTTPRequestHandler):
    disable_nagle_algorithm = True
    protocol_version = "HTTP/1.1"
    server_version = "Patrol52Guest"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(60)

    def log_message(self, fmt, *args):
        return

    def _local_request(self):
        try:
            peer = ipaddress.ip_address(self.client_address[0])
            local = ipaddress.ip_address(self.connection.getsockname()[0])
            return peer.is_loopback and local.is_loopback
        except (ValueError, OSError):
            return False

    def _valid_host(self):
        entries = self.headers.get_all("Host", [])
        if len(entries) != 1 or len(entries[0]) > 128:
            return False
        try:
            val = urlsplit("//" + entries[0])
            port = val.port or 80
            if val.username or val.password or val.path or val.query or val.fragment:
                return False
            if port != self.server.server_port:
                return False
            host = (val.hostname or "").lower()
            if host == "localhost":
                return True
            return ipaddress.ip_address(host).is_loopback
        except (ValueError, OSError):
            return False

    def _out(self, status, content_type, length, headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store, private")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def _json(self, code, data):
        raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self._out(code, "application/json; charset=utf-8", len(raw))
        if self.command != "HEAD":
            self.wfile.write(raw)

    def _send_file(self, path: Path):
        if not path or not path.is_file() or not path.resolve().is_relative_to(self.server.root):
            return self._json(404, {"error": "not_found", "message": "Ресурс недоступен."})
        size = path.stat().st_size
        sel = single_range(self.headers.get("Range"), size)
        if sel is None:
            self._out(416, "application/octet-stream", 0, {"Content-Range": f"bytes */{size}"})
            return
        start, end, partial = sel
        count = end - start + 1
        extra = {"Accept-Ranges": "bytes"}
        if partial:
            extra["Content-Range"] = f"bytes {start}-{end}/{size}"
        ext = path.suffix.lower()
        typ = CONTENT_TYPES.get(ext) or mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        with path.open("rb") as stream:
            self._out(206 if partial else 200, typ, count, extra)
            if self.command != "HEAD":
                stream.seek(start)
                while count:
                    block = stream.read(min(count, 64 * 1024))
                    if not block:
                        break
                    self.wfile.write(block)
                    count -= len(block)

    def _forward(self, body: bytes | None = None):
        conn = http.client.HTTPConnection(self.server.host_ip, self.server.host_port, timeout=60)
        headers = {}
        for key, value in self.headers.items():
            if key.lower() not in HOP:
                headers[key] = value
        headers["Host"] = f"{self.server.host_ip}:{self.server.host_port}"
        if self.command == "POST":
            headers["Origin"] = f"http://{self.server.host_ip}:{self.server.host_port}"
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(body or b""))
        try:
            conn.request(self.command, self.path, body=body, headers=headers)
            resp = conn.getresponse()
            payload = resp.read()
        except (OSError, http.client.HTTPException, socket.timeout):
            self.close_connection = True
            return self._json(502, {"error": "connection", "message": "Связь с хостом прервана. Подключение будет восстановлено автоматически."})
        finally:
            conn.close()
        self.send_response(resp.status)
        for key, value in resp.getheaders():
            low = key.lower()
            if low in HOP or low == "content-length":
                continue
            if low == "set-cookie":
                value = re.sub(r";\s*Domain=[^;]*", "", value, flags=re.I)
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)

    def _host_json(self, path):
        conn = http.client.HTTPConnection(self.server.host_ip, self.server.host_port, timeout=8)
        headers = {"Host": f"{self.server.host_ip}:{self.server.host_port}", "Accept": "application/json"}
        cookie = self.headers.get("Cookie")
        if cookie:
            headers["Cookie"] = cookie
        try:
            conn.request("GET", path, headers=headers)
            resp = conn.getresponse()
            payload = resp.read()
            return resp.status, payload
        except (OSError, http.client.HTTPException, socket.timeout):
            return 0, b""
        finally:
            conn.close()

    def _media(self, ticket: str):
        cache_key = (self.headers.get("Cookie") or "") + "\0" + ticket
        with self.server.grant_lock:
            cached = self.server.grants.get(cache_key)
        if cached is not None and cached.is_file():
            return self._send_file(cached)
        status, payload = self._host_json("/api/media-local/" + ticket)
        if status == 200:
            try:
                grant = json.loads(payload.decode("utf-8"))
            except (UnicodeError, json.JSONDecodeError, ValueError):
                grant = None
            local = local_grant_path(self.server.root, grant) if isinstance(grant, dict) else None
            if local is not None:
                with self.server.grant_lock:
                    if len(self.server.grants) > 2048:
                        self.server.grants.clear()
                    self.server.grants[cache_key] = local
                return self._send_file(local)
        return self._forward()

    def _handle(self):
        if not self._local_request() or not self._valid_host():
            self.close_connection = True
            return self._json(403, {"error": "host", "message": "Откройте игру через лаунчер."})
        u = urlsplit(self.path)
        if u.scheme or u.netloc:
            return self._json(400, {"error": "bad_target", "message": "Некорректный адрес."})
        path = unquote(u.path)
        if self.command in ("GET", "HEAD"):
            if path == "/bonus":
                self.send_response(308)
                self.send_header("Location", "/bonus/")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if path.startswith("/media/"):
                return self._media(path[7:])
            if path.startswith("/api/"):
                return self._forward()
            local = public_file(self.server.root, path)
            if local is not None and local.is_file():
                return self._send_file(local)
            return self._forward()
        if self.command == "POST":
            origin = self.headers.get("Origin")
            host = self.headers.get("Host")
            if origin != "http://" + host:
                self.close_connection = True
                return self._json(403, {"error": "origin", "message": "Откройте лобби непосредственно на хосте игры."})
            length = self.headers.get("Content-Length", "")
            if not length.isdecimal() or not 2 <= int(length) <= 8192:
                self.close_connection = True
                return self._json(400, {"error": "bad_request", "message": "Некорректная команда."})
            body = self.rfile.read(int(length))
            return self._forward(body)
        return self._json(405, {"error": "method", "message": "Метод не поддерживается."})

    def do_GET(self):
        self._handle()

    def do_HEAD(self):
        self._handle()

    def do_POST(self):
        self._handle()


def probe_host(host_ip: str, host_port: int) -> dict:
    conn = http.client.HTTPConnection(host_ip, host_port, timeout=4)
    try:
        conn.request("GET", "/api/lobby", headers={"Host": f"{host_ip}:{host_port}", "Accept": "application/json"})
        resp = conn.getresponse()
        payload = resp.read()
        if resp.status != 200:
            raise OSError("host")
        data = json.loads(payload.decode("utf-8"))
        if not isinstance(data, dict):
            raise OSError("host")
        return data
    finally:
        conn.close()
