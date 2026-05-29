"""Highscore list management. Pure logic over a list of entries."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

MAX_ENTRIES = 10


def normalize(entries: list[Mapping[str, object]]) -> list[dict[str, Any]]:
    """Return a sorted, length-capped list of valid highscore entries."""
    valid: list[dict[str, Any]] = []
    for entry in entries:
        name = entry.get("name")
        score = entry.get("score")
        if isinstance(name, str) and isinstance(score, int) and score >= 0:
            valid.append({"name": name, "score": score})
    valid.sort(key=lambda item: item["score"], reverse=True)
    return valid[:MAX_ENTRIES]


def insert(entries: list[Mapping[str, object]], name: str, score: int) -> list[dict[str, Any]]:
    """Insert a new entry and return the normalized top list."""
    if score < 0:
        raise ValueError("score must be non-negative")
    if not name:
        raise ValueError("name must be non-empty")
    combined: list[Mapping[str, object]] = [*entries, {"name": name, "score": score}]
    return normalize(combined)


def qualifies(entries: list[Mapping[str, object]], score: int) -> bool:
    """Return True if ``score`` would appear in the top list."""
    if score <= 0:
        return False
    current = normalize(entries)
    if len(current) < MAX_ENTRIES:
        return True
    lowest = current[-1]["score"]
    assert isinstance(lowest, int)
    return score > lowest
