"""Highscore list management. Pure logic over a list of entries."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from petris.domain.difficulty import Difficulty

MAX_ENTRIES = 10


def _coerce_entry(entry: Mapping[str, object]) -> dict[str, Any] | None:
    name = entry.get("name")
    score = entry.get("score")
    if not (isinstance(name, str) and isinstance(score, int) and score >= 0):
        return None
    result: dict[str, Any] = {"name": name, "score": score}
    level = entry.get("level")
    if isinstance(level, int) and level >= 0:
        result["level"] = level
    difficulty = entry.get("difficulty")
    if isinstance(difficulty, str) and difficulty in {d.value for d in Difficulty}:
        result["difficulty"] = difficulty
    return result


def normalize(entries: list[Mapping[str, object]]) -> list[dict[str, Any]]:
    """Return a sorted, length-capped list of valid highscore entries."""
    valid: list[dict[str, Any]] = []
    for entry in entries:
        coerced = _coerce_entry(entry)
        if coerced is not None:
            valid.append(coerced)
    valid.sort(key=lambda item: item["score"], reverse=True)
    return valid[:MAX_ENTRIES]


def insert(
    entries: list[Mapping[str, object]],
    name: str,
    score: int,
    *,
    level: int | None = None,
    difficulty: Difficulty | None = None,
) -> list[dict[str, Any]]:
    """Insert a new entry and return the normalized top list."""
    if score < 0:
        raise ValueError("score must be non-negative")
    if not name:
        raise ValueError("name must be non-empty")
    new_entry: dict[str, object] = {"name": name, "score": score}
    if level is not None:
        new_entry["level"] = level
    if difficulty is not None:
        new_entry["difficulty"] = difficulty.value
    combined: list[Mapping[str, object]] = [*entries, new_entry]
    return normalize(combined)


def qualifies(entries: list[Mapping[str, object]], score: int) -> bool:
    """Return True if ``score`` would appear in the top list (across all difficulties)."""
    if score <= 0:
        return False
    current = normalize(entries)
    if len(current) < MAX_ENTRIES:
        return True
    lowest = current[-1]["score"]
    assert isinstance(lowest, int)
    return score > lowest


def filter_by_difficulty(
    entries: list[Mapping[str, object]], difficulty: Difficulty | None
) -> list[dict[str, Any]]:
    """Return entries matching ``difficulty`` (or all of them if ``None``)."""
    normalized = normalize(entries)
    if difficulty is None:
        return normalized
    return [entry for entry in normalized if entry.get("difficulty") == difficulty.value]
