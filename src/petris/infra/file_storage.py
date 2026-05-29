"""Filesystem-backed config and highscore storage with safe writes and recovery."""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from petris.app.config_schema import merge_with_defaults
from petris.app.highscores import normalize

CONFIG_FILENAME = "config.json"
HIGHSCORES_FILENAME = "highscores.json"


def _atomic_write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name, dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def _read_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError):
        return None


@dataclass
class JsonConfigStorage:
    """Stores configuration as a single JSON document."""

    data_dir: Path

    @property
    def path(self) -> Path:
        return self.data_dir / CONFIG_FILENAME

    def load(self) -> Mapping[str, object]:
        raw = _read_json(self.path)
        return merge_with_defaults(raw if isinstance(raw, Mapping) else None)

    def save(self, config: Mapping[str, object]) -> None:
        merged = merge_with_defaults(config)
        _atomic_write_json(self.path, merged)


@dataclass
class JsonHighscoreStorage:
    """Stores highscores as a JSON list of {name, score} entries."""

    data_dir: Path

    @property
    def path(self) -> Path:
        return self.data_dir / HIGHSCORES_FILENAME

    def load(self) -> list[Mapping[str, object]]:
        raw = _read_json(self.path)
        if not isinstance(raw, list):
            return []
        entries = [entry for entry in raw if isinstance(entry, Mapping)]
        return list(normalize(entries))

    def save(self, entries: list[Mapping[str, object]]) -> None:
        _atomic_write_json(self.path, normalize(entries))
