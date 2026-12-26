"""Per-seat, per-cut media tickets. Actual paths and entire catalogs stay host-side."""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
from pathlib import Path, PurePosixPath


class MediaAccess:
    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        self.key_salt = secrets.token_bytes(32)
        self.by_seat: dict[str, tuple[object, dict[str, str], dict[str, str]]] = {}

    def begin(self, seat: str, epoch: object):
        existing = self.by_seat.get(seat)
        if existing is None or existing[0] != epoch:
            self.by_seat[seat] = (epoch, {}, {})

    def issue(self, seat: str, path: str) -> str:
        # Only game-data files from inside the assets directory shall be issued.
        # Public URL is neither semantic nor a reusable user-supplied path.
        if seat not in self.by_seat or not isinstance(path, str) or "\\" in path or "\0" in path:
            raise ValueError("invalid media reference")
        path = path.removeprefix("assets/")
        if any(part in ("", ".", "..") or part.startswith(".") for part in path.split("/")):
            raise ValueError("invalid media path")
        posix = PurePosixPath(path)
        # A private per-shot skeletal-motion clip is the sole JSON media type.
        # Neither the whole catalog nor any other JSON file can be ticketed.
        clip = posix.suffix == ".json" and posix.parts[:2] == ("visual", "clips") and len(posix.parts) == 3
        if posix.is_absolute() or ":" in path or not clip and posix.suffix.lower() not in {
                ".png", ".jpg", ".jpeg", ".webp", ".avif", ".mp4", ".webm", ".ogg",
                ".opus", ".wav", ".mp3", ".m4a", ".glb", ".ktx2"}:
            raise ValueError("unsupported media type")
        _, by_path, by_ticket = self.by_seat[seat]
        if path not in by_path:
            token = secrets.token_urlsafe(24)
            by_ticket[token] = path
            by_path[path] = token
        return "/media/" + by_path[path]

    def cache_key(self, seat: str, path: str) -> str:
        # Not a download capability: specific to this seat and server process.
        name = path.removeprefix("/").removeprefix("assets/")
        return hmac.new(self.key_salt, (seat + "\x00" + name).encode(), hashlib.sha256).hexdigest()[:32]

    def authorized_relative(self, seat: str, token: str) -> str | None:
        """Read only the current seat's grant. Call under the game lock."""
        if seat not in self.by_seat or not re.fullmatch(r"[a-zA-Z0-9_-]{32}", token):
            return None
        return self.by_seat[seat][2].get(token)

    def resolve_authorized(self, rel: str | None) -> Path | None:
        """Perform disk work for an already authorized path."""
        if rel is None:
            return None
        path = (self.root / rel).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            return None
        return path

    def resolve(self, seat: str, token: str) -> Path | None:
        return self.resolve_authorized(self.authorized_relative(seat, token))


_DIGESTS: dict[tuple[str, int, int], str] = {}


def file_digest(path: Path) -> tuple[int, str]:
    """Size and SHA-256 for a granted file. Cached by path, mtime and size."""
    st = path.stat()
    key = (str(path), st.st_mtime_ns, st.st_size)
    digest = _DIGESTS.get(key)
    if digest is None:
        hasher = hashlib.sha256()
        with path.open("rb") as stream:
            while True:
                block = stream.read(1024 * 1024)
                if not block:
                    break
                hasher.update(block)
        digest = hasher.hexdigest()
        if len(_DIGESTS) > 4096:
            _DIGESTS.clear()
        _DIGESTS[key] = digest
    return st.st_size, digest


def single_range(header: str | None, size: int) -> tuple[int, int, bool] | None:
    """Parse one inclusive bytes range. None = 416, not a malformed 200.

    Ordinary full GET of an empty file returns (0,-1,False); media QC will flag it.
    """
    if header is None:
        return (0, size - 1, False)
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", header.strip())
    if not match or size <= 0 or len(header) > 80:
        return None
    left, right = match.groups()
    if not left:
        if not right or int(right) == 0:
            return None
        return (max(0, size - int(right)), size - 1, True)
    start = int(left)
    end = int(right) if right else size - 1
    if start >= size or start > end:
        return None
    return (start, min(size - 1, end), True)
