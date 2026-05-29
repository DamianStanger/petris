"""Unit tests for highscore list logic."""

from __future__ import annotations

import pytest

from petris.app.highscores import MAX_ENTRIES, insert, normalize, qualifies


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
