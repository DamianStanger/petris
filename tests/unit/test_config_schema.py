"""Unit tests for config schema merging."""

from __future__ import annotations

from petris.app.config_schema import CONFIG_VERSION, DEFAULT_CONFIG, merge_with_defaults


def test_merge_with_none_returns_defaults_copy() -> None:
    merged = merge_with_defaults(None)
    assert merged == DEFAULT_CONFIG
    merged["controls"]["move_left"] = "X"
    assert DEFAULT_CONFIG["controls"]["move_left"] == "Left"


def test_merge_overrides_known_fields_only() -> None:
    raw = {
        "controls": {"move_left": "A", "unknown_key": "ignored"},
        "audio": {"music_volume": 0.1},
        "unknown_top_key": True,
        "player_name": "Dami",
    }
    merged = merge_with_defaults(raw)
    assert merged["controls"]["move_left"] == "A"
    assert merged["controls"]["move_right"] == "Right"
    assert "unknown_key" not in merged["controls"]
    assert merged["audio"]["music_volume"] == 0.1
    assert "unknown_top_key" not in merged
    assert merged["player_name"] == "Dami"
    assert merged["version"] == CONFIG_VERSION


def test_merge_ignores_wrong_types() -> None:
    raw = {"controls": "not-a-dict", "audio": {"sfx_volume": "loud"}}
    merged = merge_with_defaults(raw)
    assert merged["controls"] == DEFAULT_CONFIG["controls"]
    assert merged["audio"]["sfx_volume"] == DEFAULT_CONFIG["audio"]["sfx_volume"]


def test_merge_accepts_int_for_float_audio() -> None:
    merged = merge_with_defaults({"audio": {"music_volume": 1}})
    assert merged["audio"]["music_volume"] == 1


def test_merge_with_non_mapping_returns_defaults() -> None:
    merged = merge_with_defaults("garbage")  # type: ignore[arg-type]
    assert merged == DEFAULT_CONFIG
