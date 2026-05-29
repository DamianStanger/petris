"""Default configuration document and validation/merge helpers."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

CONFIG_VERSION = 1

DEFAULT_CONFIG: dict[str, Any] = {
    "version": CONFIG_VERSION,
    "controls": {
        "move_left": "Left",
        "move_right": "Right",
        "soft_drop": "Down",
        "hard_drop": "Space",
        "rotate_cw": "Up",
        "rotate_ccw": "Z",
        "hold": "C",
        "pause": "P",
        "restart": "R",
    },
    "audio": {
        "music_volume": 0.5,
        "sfx_volume": 0.8,
    },
    "player_name": "Player",
}


def merge_with_defaults(raw: Mapping[str, object] | None) -> dict[str, Any]:
    """Return a config dict with missing/invalid fields replaced by defaults."""
    merged: dict[str, Any] = _deep_copy(DEFAULT_CONFIG)
    if not isinstance(raw, Mapping):
        return merged
    _merge_into(merged, raw)
    merged["version"] = CONFIG_VERSION
    return merged


def _deep_copy(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _deep_copy(item) for key, item in value.items()}
    return value


def _merge_into(target: dict[str, Any], source: Mapping[str, object]) -> None:
    for key, default_value in list(target.items()):
        if key not in source:
            continue
        incoming = source[key]
        if isinstance(default_value, dict) and isinstance(incoming, Mapping):
            _merge_into(default_value, incoming)
        elif isinstance(default_value, type(incoming)) or (
            isinstance(default_value, float) and isinstance(incoming, int)
        ):
            target[key] = incoming
