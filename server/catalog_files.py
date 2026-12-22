"""Read authored private campaign and chapter catalogs from a selected game installation.
All path validation, duplicate checks and older standalone catalog support remain
in one place. This module creates no public HTTP route or shared cache.
"""
from __future__ import annotations

import json
from pathlib import Path

from .rules import StoryError, key


def _object_file(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise StoryError("object expected")
    return value


def _path_below(root, name):
    if not isinstance(name, str) or "\\" in name or "\x00" in name:
        raise StoryError("invalid catalog path")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise StoryError("missing catalog component")
    return path



def _load_visual_units(root):
    """Combine private per-chapter production maps without replacing a shot."""
    art = root / "art"
    base_file = art / "catalog.json"
    units = art / "units"
    # Private authored files, never public static routes. Read only normal
    # chapter names, not editor backups, temporary fragments or directories.
    if units.is_symlink() or art.is_symlink():
        raise StoryError("invalid private art directory")
    extras = sorted(units.glob("E[0-9][0-9].json"))

    def unique(pairs):
        obj = {}
        for name, value in pairs:
            if name in obj:
                raise StoryError("duplicate key in private art")
            obj[name] = value
        return obj

    def read(path):
        value = json.loads(_path_below(root, path.relative_to(root).as_posix()).read_text(
            encoding="utf-8-sig"), object_pairs_hook=unique)
        if not isinstance(value, dict):
            raise StoryError("object expected in private art")
        return value

    base = read(base_file) if base_file.is_file() else {}
    if not extras:
        return base  # existing stand-alone catalog format, including no artwork yet
    if base and (type(base.get("schema")) is not int or base["schema"] != 1
                 or not isinstance(base.get("shots"), dict)):
        raise StoryError("invalid private art catalog")
    shots = dict(base.get("shots", {}))
    for file in extras:
        group = read(file)
        if type(group.get("schema")) is not int or group["schema"] != 1 or not isinstance(group.get("shots"), dict):
            raise StoryError("invalid private art unit")
        for shot, row in group["shots"].items():
            if not key(shot).startswith(file.stem + ".") or shot in shots or not isinstance(row, dict):
                raise StoryError("conflicting private art shot")
            shots[shot] = row
    return dict(base, schema=1, shots=shots)

def load_campaign(cls, root):
    root = Path(root)
    story_dir = root / "story"
    data = _object_file(story_dir / "campaign.json")
    if "episodes" in data:
        merged = {}
        for file in data["episodes"]:
            ep = _object_file(_path_below(story_dir, file))
            if ep.get("schema") != 1 or not isinstance(ep.get("scenes"), dict):
                raise StoryError("episode schema")
            if merged.keys() & ep["scenes"].keys():
                raise StoryError("duplicate scene")
            merged.update(ep["scenes"])
        data = dict(data, scenes=merged)
    assets = []
    for relative in ("audio/catalog.json", "audio/foley.json", "art/catalog.json", "story/cast.json", "story/ranks.json"):
        file = root / relative
        if relative == "art/catalog.json":
            assets.append(_load_visual_units(root))
        else:
            assets.append(_object_file(file) if file.is_file() else {})
    return cls(data, *assets)
