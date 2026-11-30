"""Réglages persistants de RetroHub (config/settings.json)."""
from __future__ import annotations

import json
from pathlib import Path

DEFAULTS = {"fullscreen": True, "recent": []}
MAX_RECENT = 8


class Settings:
    def __init__(self, path: Path):
        self.path = path
        self.data = dict(DEFAULTS)
        self.load()

    def load(self) -> None:
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                self.data.update(loaded)
        except (OSError, ValueError):
            pass

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8"
            )
        except OSError:
            pass

    @property
    def fullscreen(self) -> bool:
        return bool(self.data.get("fullscreen", True))

    @property
    def recent(self) -> list[dict]:
        return list(self.data.get("recent", []))

    def add_recent(self, console_id: str, rom: Path) -> None:
        entry = {"console": console_id, "path": str(rom), "name": rom.stem}
        items = [e for e in self.recent if e.get("path") != entry["path"]]
        self.data["recent"] = ([entry] + items)[:MAX_RECENT]
        self.save()
