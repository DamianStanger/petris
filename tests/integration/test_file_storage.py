"""Integration tests for file-based config and highscore storage."""

from __future__ import annotations

import json
from pathlib import Path

from petris.app.config_schema import CONFIG_VERSION, DEFAULT_CONFIG
from petris.infra.file_storage import JsonConfigStorage, JsonHighscoreStorage


def test_config_load_returns_defaults_when_missing(tmp_path: Path) -> None:
    storage = JsonConfigStorage(tmp_path)
    config = storage.load()
    assert config == DEFAULT_CONFIG


def test_config_round_trip(tmp_path: Path) -> None:
    storage = JsonConfigStorage(tmp_path)
    storage.save({"player_name": "Dami", "audio": {"music_volume": 0.2}})
    loaded = storage.load()
    assert loaded["player_name"] == "Dami"
    assert loaded["audio"]["music_volume"] == 0.2
    assert loaded["version"] == CONFIG_VERSION
    # File exists and is valid JSON on disk.
    data = json.loads((tmp_path / "config.json").read_text(encoding="utf-8"))
    assert data["player_name"] == "Dami"


def test_config_recovers_from_malformed_file(tmp_path: Path) -> None:
    (tmp_path / "config.json").write_text("{not json", encoding="utf-8")
    storage = JsonConfigStorage(tmp_path)
    assert storage.load() == DEFAULT_CONFIG


def test_config_recovers_from_non_object_root(tmp_path: Path) -> None:
    (tmp_path / "config.json").write_text("[1,2,3]", encoding="utf-8")
    storage = JsonConfigStorage(tmp_path)
    assert storage.load() == DEFAULT_CONFIG


def test_highscores_load_empty_when_missing(tmp_path: Path) -> None:
    storage = JsonHighscoreStorage(tmp_path)
    assert storage.load() == []


def test_highscores_round_trip_and_normalization(tmp_path: Path) -> None:
    storage = JsonHighscoreStorage(tmp_path)
    storage.save([{"name": "A", "score": 10}, {"name": "B", "score": 50}])
    loaded = storage.load()
    assert [entry["name"] for entry in loaded] == ["B", "A"]


def test_highscores_recovers_from_malformed_file(tmp_path: Path) -> None:
    (tmp_path / "highscores.json").write_text("garbage", encoding="utf-8")
    storage = JsonHighscoreStorage(tmp_path)
    assert storage.load() == []


def test_highscores_recovers_from_non_list_root(tmp_path: Path) -> None:
    (tmp_path / "highscores.json").write_text('{"oops": true}', encoding="utf-8")
    storage = JsonHighscoreStorage(tmp_path)
    assert storage.load() == []


def test_atomic_write_creates_no_leftover_temp(tmp_path: Path) -> None:
    storage = JsonHighscoreStorage(tmp_path)
    storage.save([{"name": "X", "score": 1}])
    leftovers = [p for p in tmp_path.iterdir() if p.name != "highscores.json"]
    assert leftovers == []
