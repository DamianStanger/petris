"""Unit tests for highscore list logic."""

from __future__ import annotations

import pytest

from petris.app.highscores import MAX_ENTRIES, filter_by_difficulty, insert, normalize, qualifies
from petris.domain.difficulty import Difficulty


def test_normalize_filters_invalid_and_sorts_desc() -> None:
    entries = [
        {"name": "A", "score": 100},
        {"name": "B", "score": -5},
        {"name": 42, "score": 10},
        {"name": "C", "score": "high"},
        {"name": "D", "score": 200},
    ]
    result = normalize(entries)
    assert [e["name"] for e in result] == ["D", "A"]


def test_normalize_caps_to_max_entries() -> None:
    entries = [{"name": f"P{i}", "score": i} for i in range(MAX_ENTRIES + 5)]
    result = normalize(entries)
    assert len(result) == MAX_ENTRIES
    assert result[0]["score"] == MAX_ENTRIES + 4


def test_insert_adds_and_returns_sorted_top_n() -> None:
    existing: list[dict[str, object]] = [{"name": "A", "score": 10}]
    result = insert(existing, "B", 50)
    assert result[0] == {"name": "B", "score": 50}
    assert result[1] == {"name": "A", "score": 10}


def test_insert_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        insert([], "X", -1)
    with pytest.raises(ValueError):
        insert([], "", 10)


def test_qualifies_when_list_not_full() -> None:
    assert qualifies([], 50)
    assert not qualifies([], 0)


def test_qualifies_when_list_full() -> None:
    full = [{"name": f"P{i}", "score": (i + 1) * 10} for i in range(MAX_ENTRIES)]
    assert qualifies(full, 999)
    assert not qualifies(full, 5)


def test_normalize_preserves_level_and_difficulty_when_present() -> None:
    entries = [{"name": "A", "score": 10, "level": 3, "difficulty": "hard"}]
    result = normalize(entries)
    assert result[0]["level"] == 3
    assert result[0]["difficulty"] == "hard"


def test_normalize_drops_invalid_difficulty() -> None:
    entries = [{"name": "A", "score": 10, "level": 3, "difficulty": "bogus"}]
    result = normalize(entries)
    assert "difficulty" not in result[0]


def test_insert_includes_level_and_difficulty_when_provided() -> None:
    result = insert([], "X", 100, level=4, difficulty=Difficulty.INSANE)
    assert result[0]["level"] == 4
    assert result[0]["difficulty"] == "insane"


def test_filter_by_difficulty_returns_matching_only() -> None:
    entries = [
        {"name": "A", "score": 10, "difficulty": "easy"},
        {"name": "B", "score": 20, "difficulty": "hard"},
        {"name": "C", "score": 5},  # legacy entry, no difficulty
    ]
    only_hard = filter_by_difficulty(entries, Difficulty.HARD)
    assert [e["name"] for e in only_hard] == ["B"]
    all_entries = filter_by_difficulty(entries, None)
    assert len(all_entries) == 3
