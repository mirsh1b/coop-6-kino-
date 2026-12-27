"""Portable Patrol 52 LAN host. Launch: python server/main.py [--no-browser]."""
from __future__ import annotations

import argparse
import contextlib
import gzip
import ipaddress
import json
import mimetypes
import os
import re
import socket
import socketserver
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.cookies import SimpleCookie, CookieError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from server.addresses import discover_links
from server.campaign import Campaign
from server.game import Game, Reject
from server.media import single_range
from server.rules import StoryError
from server.store import SaveError, SaveStore

COOKIE = "p52_seat"
PUBLIC_VENDOR = {"three.mjs", "gltf.mjs", "geometry.mjs", "skeleton.mjs", "three.LICENSE.txt"}
CLIENT_SUFFIXES = {".html", ".css", ".js", ".mjs", ".svg", ".woff", ".woff2", ".ico", ".png", ".webp"}
CONTENT_TYPES = {".mjs":"text/javascript; charset=utf-8", ".js":"text/javascript; charset=utf-8",
                 ".glb":"model/gltf-binary", ".json":"application/json; charset=utf-8", ".ogg":"audio/ogg", ".opus":"audio/ogg", ".wav":"audio/wav",
                 ".html":"text/html; charset=utf-8", ".css":"text/css; charset=utf-8",
                 ".svg":"image/svg+xml", ".mp4":"video/mp4", ".webm":"video/webm"}


class LANServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False if os.name == "nt" else True
    request_queue_size = 24

    def __init__(self, addr, root, game):
        self.root, self.game = Path(root).resolve(), game
        super().__init__(addr, Handler)
        bound = ipaddress.ip_address(self.server_address[0])
        self.invite_enabled = not bound.is_loopback
        # A loopback-only QA or personal host cannot be reached with a LAN link.
        self.links = discover_links(self.server_port) if self.invite_enabled else []
        if not bound.is_unspecified:
            self.links = [x for x in self.links if urlsplit(x["url"]).hostname == str(bound)]

    def server_bind(self):
        # HTTPServer normally resolves a fully-qualified host name here. Our
        # lobby intentionally uses IP literals and never needs a DNS reverse lookup.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]

    def handle_error(self, request, client_address):
        # No request paths, tokens, nicknames or internal network addresses in logs.
        print("Соединение было закрыто до завершения запроса.", file=sys.stderr)


class Handler(BaseHTTPRequestHandler):
    # Browser polling reuses TCP; delayed ACK + Nagle otherwise cost ~40 ms.
    disable_nagle_algorithm = True
    protocol_version = "HTTP/1.1"
    server_version = "Patrol52"
    sys_version = ""

    def setup(self):
        super().setup()
        # Scene files over Radmin can exceed a short stall budget; 8s dropped
        # large grants and left the partner sitting on a loading hold.
        self.connection.settimeout(60)

    def log_message(self, fmt, *args):
        return

    def _valid_host(self):
        entries = self.headers.get_all("Host", [])
        if len(entries) != 1 or len(entries[0]) > 128:
            return False
        try:
            val = urlsplit("//" + entries[0])
            port = val.port or 80
            if val.username or val.password or val.path or val.query or val.fragment or port != self.server.server_port:
                return False
            host = val.hostname or ""
            local = ipaddress.ip_address(self.connection.getsockname()[0])
            peer = ipaddress.ip_address(self.client_address[0])
            if host.lower() == "localhost":
                return local.is_loopback and peer.is_loopback
            return ipaddress.ip_address(host) == local
        except (ValueError, OSError):
            return False

    def _local_peer(self):
        try:
            return ipaddress.ip_address(self.client_address[0]).is_loopback and ipaddress.ip_address(
                self.connection.getsockname()[0]).is_loopback
        except (ValueError, OSError):
            return False

    def _cookie(self):
        raw = self.headers.get("Cookie", "")
        if len(raw) > 4000:
            return None
        values = SimpleCookie()
        try:
            values.load(raw)
        except CookieError:
            return None
        return values[COOKIE].value if COOKIE in values else None

    def _out(self, status, content_type, length, headers=None, private=True):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        if self.close_connection:
            # HTTP/1.1 peers may otherwise reuse the already closed socket for
            # their next (non-retriable) confirmed POST after a valid rejection.
            self.send_header("Connection", "close")
        self.send_header("Cache-Control", "no-store, private" if private else "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; "
                         "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
                         "connect-src 'self' blob: data:; media-src 'self' blob:; "
                         "worker-src 'self' blob:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        for k,v in (headers or {}).items():
            self.send_header(k,v)
        self.end_headers()

    def _json(self, code, data, extra=None):
        data = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
        if code == 200 and len(data) >= 4096:
            extra = dict(extra or {}, Vary="Accept-Encoding")
            if any(x.strip()=="gzip" for x in self.headers.get("Accept-Encoding", "").lower().split(",")):
                data = gzip.compress(data, compresslevel=1, mtime=0)
                extra["Content-Encoding"] = "gzip"
        self._out(code, "application/json; charset=utf-8", len(data), extra)
        if self.command != "HEAD":
            self.wfile.write(data)

    def _public_file(self, url_path):
        root = self.server.root
        if url_path in ("/", "/index.html"):
            return root / "client" / "index.html"
        # Standalone public bonus cinema. This is not a campaign node, seat
        # projection, or private media grant; the ordinary client allowlist
        # still governs every subresource.
        if url_path == "/bonus/":
            return root / "client" / "bonus" / "index.html"
        if url_path in ("/assets/visual/stage.mjs", "/assets/visual/rain_shop.mjs", "/assets/visual/motion.mjs", "/assets/visual/look.mjs", "/assets/visual/portrait_atlas.mjs", "/assets/visual/skin_frusta.mjs", "/assets/visual/pose_palette.mjs", "/assets/visual/e02_public_facade.mjs", "/assets/visual/e01_passage.mjs", "/assets/visual/reading_box_surface.mjs", "/assets/visual/station_copy_annex.mjs"):
            return root / "assets" / "visual" / url_path.rsplit("/", 1)[-1]
        if url_path in ("/assets/visual/court_paper_grip.mjs", "/assets/visual/stage_space.mjs", "/assets/visual/stage_lighting.mjs", "/assets/visual/stage_paths.mjs", "/assets/visual/stage_props.mjs", "/assets/visual/stage_ticket.mjs", "/assets/visual/stage_retirement.mjs"):
            return root / "assets" / "visual" / url_path.rsplit("/", 1)[-1]
        if url_path.startswith("/assets/visual/vendor/"):
            name = url_path.rsplit("/", 1)[-1]
            return root / "assets" / "visual" / "vendor" / name if (
                name in PUBLIC_VENDOR and url_path == "/assets/visual/vendor/" + name) else None
        # The HTTP root is not the Git root. Only static UI runtime from the
        # client/ package; never serve manifests, source maps, tests, saves etc.
        path = url_path.removeprefix("/")
        if not path or "\\" in path or "%" in path or len(path) > 500:
            return None
        parts = path.split("/")
        if any(not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", p) or p.lower() in (
                "tests", "test", "fixtures", "qa", "dev", "debug") for p in parts):
            return None
        file = (root / "client" / path).resolve()
        return file if file.is_relative_to(root / "client") and file.suffix.lower() in CLIENT_SUFFIXES else None

    def _file(self, path, private):
        if not path or not path.is_file() or not path.resolve().is_relative_to(self.server.root):
            raise Reject(404, "not_found", "Ресурс недоступен.")
        size = path.stat().st_size
        sel = single_range(self.headers.get("Range"), size)
        if sel is None:
            self._out(416, "application/octet-stream", 0, {"Content-Range": f"bytes */{size}"})
            return
        start, end, partial = sel
        count = end - start + 1
        extra = {"Accept-Ranges":"bytes"}
        if path.resolve() == self.server.root / "client" / "bonus" / "index.html":
            # The self-contained procedural page has no API, sockets, audio,
            # external models, form submission, or campaign resource request.
            # A second CSP intersects the normal host CSP; it cannot relax it.
            extra["Content-Security-Policy"] = "connect-src 'none'; media-src 'none'; form-action 'none'"
        if partial:
            extra["Content-Range"] = f"bytes {start}-{end}/{size}"
        ext = path.suffix.lower()
        typ = CONTENT_TYPES.get(ext) or mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        # VPN bandwidth dominates large sets and motion tracks. Compress only
        # complete, negotiated responses, after the normal seat authorization.
        if not partial and ext in {".glb", ".json", ".mjs", ".js", ".css"} and 4096 <= size <= 16*1024*1024:
            extra["Vary"] = "Accept-Encoding"
            accepted = self.headers.get("Accept-Encoding", "").lower().split(",")
            if not self._local_peer() and any(x.strip()=="gzip" for x in accepted):
                compressed = gzip.compress(path.read_bytes(), compresslevel=2, mtime=0)
                if len(compressed) < size:
                    extra["Content-Encoding"] = "gzip"
                    self._out(200, typ, len(compressed), extra, private)
                    if self.command != "HEAD":
                        self.wfile.write(compressed)
                    return
        with path.open("rb") as stream:
            self._out(206 if partial else 200, typ, count, extra, private)
            if self.command != "HEAD":
                stream.seek(start)
                while count:
                    block = stream.read(min(count, 64 * 1024))
                    if not block:
                        break
                    self.wfile.write(block)
                    count -= len(block)

    def _get(self):
        u = urlsplit(self.path)
        if u.scheme or u.netloc:
            raise Reject(400, "bad_target", "Некорректный адрес.")
        p = unquote(u.path)
        if p == "/bonus":
            # Canonical directory URL so relative in-page modules work. No
            # cookie, save, presence, or campaign call on either static URL.
            return self._out(308, "text/plain; charset=utf-8", 0, {"Location":"/bonus/"}, False)
        if p == "/api/lobby":
            local = self._local_peer()
            data = self.server.game.lobby(self.server.links if local else [])
            data["canInvite"] = bool(local and self.server.invite_enabled)
            if data["canInvite"]:
                data["port"] = self.server.server_port
            return self._json(200, data)
        if p == "/api/state":
            q = parse_qs(u.query, keep_blank_values=True)
            def number(name):
                value = q.get(name, [])
                return int(value[0]) if len(value)==1 and value[0].isascii() and value[0].isdecimal() and len(value[0])<=10 else None
            frame = (number("rev"), number("playedMs")) if "playedMs" in q and "rev" in q else None
            tag = q.get("seen", [])
            seen = tag[0] if len(tag)==1 and len(tag[0])==22 else None
            # Absent means legacy. A supplied blank/malformed or repeated
            # scope must never downgrade the person's claim to legacy mode.
            ack=q.get("ackTag")
            ack_tag=(ack[0] if len(ack)==1 and re.fullmatch(r"[A-Za-z0-9_-]{22}",ack[0]) else "") if ack is not None else None
            return self._json(200, self.server.game.state(self._cookie(), q.get("fresh") == ["1"], frame,
                                                         q.get("recover") == ["1"], q.get("relay") == ["1"], seen, ack_tag))
        if p.startswith("/media/"):
            return self._file(self.server.game.media_path(self._cookie(), p[7:]), True)
        if p.startswith("/api/media-local/"):
            ticket = p[len("/api/media-local/"):]
            grant = self.server.game.media_local(self._cookie(), ticket)
            if grant is None:
                raise Reject(404, "not_found", "Ресурс недоступен.")
            return self._json(200, grant)
        return self._file(self._public_file(p), False)

    def _post(self):
        target = urlsplit(self.path)
        if target.scheme or target.netloc or target.query or target.path not in ("/api/join", "/api/action"):
            raise Reject(404, "not_found", "Неизвестная команда.")
        host = self.headers["Host"]
        if self.headers.get("Origin") != "http://" + host:
            raise Reject(403, "origin", "Откройте лобби непосредственно на хосте игры.")
        if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
            raise Reject(415, "json_required", "Требуется JSON.")
        try:
            lengths = self.headers.get_all("Content-Length", [])
            if len(lengths) != 1 or not lengths[0].isdecimal():
                raise ValueError
            n = int(lengths[0])
            if not 2 <= n <= 8192:
                raise ValueError
            body = json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, UnicodeError, RecursionError):
            raise Reject(400, "bad_request", "Некорректная команда.") from None
        if target.path == "/api/join":
            token, data = self.server.game.join(body, self._cookie())
            return self._json(200, data, {"Set-Cookie": f"{COOKIE}={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000"})
        data = self.server.game.action(self._cookie(), body)
        extra = {"Set-Cookie": f"{COOKIE}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"} if data.get("left") else None
        return self._json(200, data, extra)

    def _handle(self, action):
        try:
            if not self._valid_host():
                raise Reject(403, "host", "Откройте игру по адресу из лобби.")
            action()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, socket.timeout):
            self.close_connection = True
        except Reject as e:
            # Close after malformed POST: unread payload must not become the next request.
            self.close_connection = True
            self._json(e.status, {"error": e.code, "message": e.message})
        except (SaveError, StoryError, KeyError) as e:
            self.close_connection = True
            save = isinstance(e, SaveError)
            self._json(503, {"error": "save_error" if save else "content_error",
                             "message": "Не удалось записать сохранение на хосте." if save else
                                        "В этой версии сборки не заполнен игровой материал. Состояние сохранено."})

    def do_GET(self):
        self._handle(self._get)

    def do_HEAD(self):
        self._handle(self._get)

    def do_POST(self):
        self._handle(self._post)


@contextlib.contextmanager
def host_lock(data_dir):
    """Two servers using the same save directory must not overwrite one another."""
    root = Path(data_dir)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = (root / ".host.lock").open("a+b")
    try:
        try:
            if os.name == "nt":
                import msvcrt
                file.seek(0, os.SEEK_END)
                if file.tell() == 0:
                    file.write(b"\x00"); file.flush()
                file.seek(0)
                msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise SaveError("Эта папка сохранения уже открыта другим хостом.") from exc
        yield
    finally:
        file.close()


def main(argv=None):
    # Native Windows terminals support Unicode; redirected/QA streams may
    # otherwise default to a code page unable to represent Russian text.
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    cli = argparse.ArgumentParser(description="Патруль 52: кооперативный LAN-хост")
    cli.add_argument("--bind", default="0.0.0.0", help="IPv4 адрес адаптера (по умолчанию все)")
    cli.add_argument("--port", type=int, default=3852)
    cli.add_argument("--data-dir", type=Path, default=ROOT / "saves")
    cli.add_argument("--no-browser", action="store_true")
    cli.add_argument("--extended-cut", action="store_true",
                     help="Расширенный монтаж для новой кампании; уже начатая сохраняет свой монтаж.")
    args = cli.parse_args(argv)
    if not 0 <= args.port <= 65535:
        cli.error("--port вне диапазона")
    try:
        with host_lock(args.data_dir):
            g = Game(Campaign.from_disk(ROOT), SaveStore(args.data_dir), ROOT / "assets", extended_cut=args.extended_cut)
            with LANServer((args.bind, args.port), ROOT, g) as httpd:
                port = httpd.server_address[1]
                display = "127.0.0.1" if args.bind == "0.0.0.0" else args.bind
                print(f"Патруль 52 — лобби: http://{display}:{port}/", flush=True)
                if not args.no_browser:
                    threading.Timer(.2, lambda: webbrowser.open(f"http://{display}:{port}/")).start()
                try:
                    httpd.serve_forever(poll_interval=.3)
                except KeyboardInterrupt:
                    pass
                finally:
                    with g.lock:
                        g._advance(g.clock())
                        g._save()
        return 0
    except (OSError, StoryError, SaveError, ValueError) as ex:
        # Keep errors useful locally. No logs/files uploaded by the runtime.
        print(f"Не удалось запустить хост: {ex}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
