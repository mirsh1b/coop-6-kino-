"""Versioned, atomic, mirrored saves. No secrets or host-specific diagnostics are logged."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import tempfile
from pathlib import Path


class SaveError(RuntimeError):
    """The host cannot safely load or commit the current session."""


def _bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


class SaveStore:
    """One writer (Game's lock), two latest-snapshot replicas, chapter safety copies.

    Never silently start over with a previously occupied but unreadable save.
    Checkpoints aren't an API or a player-visible chapter/rewind menu.
    """
    VERSION = 1
    MAX_BYTES = 16 * 1024 * 1024

    def __init__(self, directory: Path):
        self.directory = Path(directory)
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.generation = 0

    def _replace(self, path: Path, data: bytes):
        # A same-volume temp and fsync + replace also work on Windows with paths
        # containing spaces or Cyrillic. No caller-supplied filename is accepted.
        fd, tmp = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, path)
        finally:
            try:
                os.unlink(tmp)
            except FileNotFoundError:
                pass

    @staticmethod
    def _valid(path: Path):
        if path.stat().st_size > SaveStore.MAX_BYTES:
            raise ValueError("save too large")
        envelope = json.loads(path.read_bytes())
        if not isinstance(envelope, dict):
            raise ValueError("envelope")
        if envelope.get("version") != SaveStore.VERSION:
            raise ValueError("unsupported schema")
        data = {"generation": envelope["generation"], "version": envelope["version"], "state": envelope["state"]}
        if type(data["generation"]) is not int or data["generation"] < 1 or not isinstance(data["state"], dict):
            raise ValueError("bad generation/state")
        if not hmac.compare_digest(hashlib.sha256(_bytes(data)).hexdigest(), str(envelope["sha256"])):
            raise ValueError("bad checksum")
        return data

    def load(self) -> dict | None:
        found = False
        candidates = []
        for name in ("session.json", "session.mirror.json"):
            path = self.directory / name
            try:
                data = self._valid(path)
            except FileNotFoundError:
                continue
            except (OSError, ValueError, UnicodeError, KeyError, TypeError):
                found = True
                continue
            candidates.append(data)
        if not candidates:
            if found:
                raise SaveError("Обе копии сохранения не читаются. Исходные файлы оставлены без изменений.")
            # A chapter checkpoint is evidence this directory was already in use;
            # never start a fresh run here and later overwrite the only old copy.
            # Nor silently resume the chapter: it may precede a committed choice.
            try:
                has_checkpoint = any(
                    re.fullmatch(r"E(?:0[1-9]|10)\.json", child.name)
                    for child in (self.directory / "chapters").iterdir()
                )
            except FileNotFoundError:
                has_checkpoint = False
            except OSError as exc:
                raise SaveError("Не удалось проверить резервные копии глав. Проверьте папку сохранений.") from exc
            if has_checkpoint:
                raise SaveError("Обе текущие копии отсутствуют, но сохранилась копия главы. "
                                "Для новой игры укажите другую пустую папку сохранений.")
            return None
        if len(candidates) == 2:
            a, b = candidates
            # A normal commit can leave an older mirror. Different valid states
            # *at the same generation* have no ordering: do not discard a vote
            # merely because its file was called the mirror after a manual copy.
            if a["generation"] == b["generation"] and _bytes(a["state"]) != _bytes(b["state"]):
                raise SaveError("Копии сохранения одной версии содержат разный прогресс. "
                                "Обе оставлены без изменений. Восстановите согласованную пару из резервной папки.")
        best = max(candidates, key=lambda x: x["generation"])
        self.generation = best["generation"]
        return best["state"]

    def write(self, state: dict, chapter: str | None = None):
        if chapter is not None and not re.fullmatch(r"E(?:0[1-9]|10)", chapter):
            raise ValueError("invalid checkpoint id")
        generation = self.generation + 1
        data = {"version": self.VERSION, "generation": generation, "state": state}
        encoded = _bytes(dict(data, sha256=hashlib.sha256(_bytes(data)).hexdigest()))
        # Never replace the last usable generation with one load() cannot reopen.
        # Count the entire UTF-8 envelope, including its checksum and metadata.
        if len(encoded) > self.MAX_BYTES:
            raise SaveError("Размер сохранения превышает допустимый. Предыдущие копии не изменены.")
        # The primary commit point. If it fails, do not acknowledge a decision.
        try:
            self._replace(self.directory / "session.json", encoded)
        except OSError as exc:
            raise SaveError("Не удалось сохранить игру. Проверьте свободное место и доступ к папке сохранений.") from exc
        self.generation = generation
        warnings = []
        try:
            self._replace(self.directory / "session.mirror.json", encoded)
        except OSError:
            warnings.append("mirror")
        if chapter:
            try:
                checkpoints = self.directory / "chapters"
                checkpoints.mkdir(mode=0o700, exist_ok=True)
                self._replace(checkpoints / (chapter + ".json"), encoded)
            except OSError:
                warnings.append("chapter")
        return warnings
