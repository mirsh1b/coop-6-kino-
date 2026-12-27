"""Two-seat launcher. Both players unpack the full folder and start START.bat."""
from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from launcher.proxy import GuestServer, parse_host_target, probe_host
from server.addresses import discover_links

LAUNCHER_PORT = 3849
HOST_PORT = 3852
GUEST_PORT = 3853


def python_bin() -> str:
    bundled = ROOT / "runtime" / "python.exe"
    return str(bundled) if bundled.is_file() else sys.executable


def port_busy(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def free_port(preferred: int) -> int:
    for port in range(preferred, preferred + 20):
        if port_busy(port):
            continue
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise OSError("Нет свободного локального порта.")


def wait_http(url_host: str, port: int, proc=None, timeout: float = 12) -> None:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        if proc is not None and proc.poll() is not None:
            raise OSError("Хост сразу закрылся. Закройте прошлую копию игры и повторите.")
        try:
            probe_host(url_host, port)
            if proc is not None and proc.poll() is not None:
                raise OSError("Хост сразу закрылся. Закройте прошлую копию игры и повторите.")
            return
        except OSError as exc:
            if proc is not None and proc.poll() is not None:
                raise OSError("Хост сразу закрылся. Закройте прошлую копию игры и повторите.") from exc
            last = exc
            time.sleep(0.15)
    raise OSError("Хост не ответил вовремя.") from last


def browser_candidates() -> list[Path]:
    env = os.environ
    names = [
        Path(env.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
        Path(env.get("ProgramFiles", r"C:\Program Files")) / "Microsoft/Edge/Application/msedge.exe",
        Path(env.get("LocalAppData", "")) / "Google/Chrome/Application/chrome.exe",
        Path(env.get("ProgramFiles", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe",
    ]
    return [p for p in names if p.is_file()]


def open_game_window(url: str, profile: str) -> None:
    data_dir = Path(os.environ.get("LOCALAPPDATA", str(ROOT / "saves"))) / "Patrol52" / profile
    data_dir.mkdir(parents=True, exist_ok=True)
    for exe in browser_candidates():
        try:
            subprocess.Popen(
                [str(exe), f"--app={url}", f"--user-data-dir={data_dir}",
                 "--no-first-run", "--disable-features=Translate",
                 "--autoplay-policy=no-user-gesture-required",
                 "--window-size=1366,768"],
                close_fds=True,
            )
            return
        except OSError:
            continue
    webbrowser.open(url)


class Session:
    def __init__(self):
        self.lock = threading.Lock()
        self.mode = "idle"
        self.host_proc = None
        self.guest = None
        self.guest_thread = None
        self.invite = ""
        self.host_target = ""
        self.game_url = ""
        self.error = ""

    def status(self):
        with self.lock:
            return {
                "mode": self.mode,
                "invite": self.invite,
                "host": self.host_target,
                "gameUrl": self.game_url,
                "error": self.error,
            }

    def start_host(self):
        with self.lock:
            if self.mode != "idle":
                raise RuntimeError("Лаунчер уже запущен.")
            self.error = ""
            if port_busy(HOST_PORT):
                raise RuntimeError("Порт 3852 уже занят. Закройте прошлую копию Патруля 52 и снова нажмите «Я хост».")
            port = HOST_PORT
            cmd = [python_bin(), "-B", "-m", "server.main", "--no-browser", "--port", str(port)]
            self.host_proc = subprocess.Popen(cmd, cwd=str(ROOT))
            self.mode = "host"
        try:
            wait_http("127.0.0.1", port, self.host_proc)
        except OSError:
            self.stop()
            raise RuntimeError("Не удалось запустить хост. Закройте прошлую копию игры и повторите.")
        links = discover_links(port)
        invite = next((x["url"] for x in links if x.get("preferred")), links[0]["url"] if links else "")
        game_url = f"http://127.0.0.1:{port}/"
        with self.lock:
            self.invite = invite.replace("http://", "").rstrip("/")
            self.game_url = game_url
        open_game_window(game_url, "host-window")
        return self.status()

    def start_guest(self, target: str):
        host_ip, host_port = parse_host_target(target, HOST_PORT)
        try:
            probe_host(host_ip, host_port)
        except OSError as exc:
            raise RuntimeError("Нет связи с хостом. Проверьте Radmin VPN и IPv4 хоста.") from exc
        with self.lock:
            if self.mode != "idle":
                raise RuntimeError("Лаунчер уже запущен.")
            port = GUEST_PORT if not port_busy(GUEST_PORT) else free_port(GUEST_PORT)
            server = GuestServer(("127.0.0.1", port), ROOT, host_ip, host_port)
            thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True)
            thread.start()
            self.guest, self.guest_thread = server, thread
            self.mode = "guest"
            self.host_target = f"{host_ip}:{host_port}"
            self.game_url = f"http://127.0.0.1:{port}/"
        open_game_window(self.game_url, "guest-window")
        return self.status()

    def stop(self):
        with self.lock:
            proc, guest = self.host_proc, self.guest
            self.host_proc = self.guest = self.guest_thread = None
            self.mode = "idle"
            self.invite = self.host_target = self.game_url = ""
            self.error = ""
        if guest is not None:
            guest.shutdown()
            guest.server_close()
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=4)
            except subprocess.TimeoutExpired:
                proc.kill()

SESSION = Session()


class LaunchHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        return

    def _json(self, code, data):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self):
        length = self.headers.get("Content-Length", "0")
        if not length.isdecimal() or int(length) > 2000:
            raise ValueError("body")
        if int(length) == 0:
            return {}
        data = json.loads(self.rfile.read(int(length)).decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("body")
        return data

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            page = (Path(__file__).with_name("index.html")).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(page)
            return
        if path == "/launcher/status":
            if SESSION.host_proc is not None and SESSION.host_proc.poll() is not None:
                SESSION.stop()
                SESSION.error = "Хост остановился. Закройте прошлую копию игры и запустите снова."
            return self._json(200, SESSION.status())
        self._json(404, {"error": "not_found", "message": "Нет такой команды."})

    def do_POST(self):
        path = urlsplit(self.path).path
        try:
            body = self._read_json()
            if path == "/launcher/host":
                return self._json(200, SESSION.start_host())
            if path == "/launcher/join":
                return self._json(200, SESSION.start_guest(str(body.get("target") or "")))
            if path == "/launcher/stop":
                SESSION.stop()
                return self._json(200, SESSION.status())
        except (ValueError, RuntimeError, OSError) as exc:
            return self._json(400, {"error": "launch", "message": str(exc) or "Некорректный адрес хоста."})
        self._json(404, {"error": "not_found", "message": "Нет такой команды."})


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    cli = argparse.ArgumentParser(description="Патруль 52: лаунчер для двух игроков")
    cli.add_argument("--host", action="store_true")
    cli.add_argument("--join", default="")
    cli.add_argument("--no-browser", action="store_true")
    args = cli.parse_args(argv)
    port = free_port(LAUNCHER_PORT)
    httpd = ThreadingHTTPServer(("127.0.0.1", port), LaunchHandler)
    thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{port}/"
    print(f"Патруль 52 — лаунчер: {url}", flush=True)
    print("Оба игрока держат полную папку игры. Не закрывайте это окно.", flush=True)
    try:
        if args.host:
            SESSION.start_host()
        elif args.join:
            SESSION.start_guest(args.join)
        elif not args.no_browser:
            webbrowser.open(url)
        while True:
            time.sleep(0.4)
            if SESSION.host_proc is not None and SESSION.host_proc.poll() is not None:
                SESSION.stop()
    except KeyboardInterrupt:
        pass
    finally:
        SESSION.stop()
        httpd.shutdown()
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
