"""Difficulty levels: gravity multipliers and score multipliers."""

from __future__ import annotations

from enum import Enum


class Difficulty(str, Enum):
    """Player-selectable difficulty tiers."""

    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"
    INSANE = "insane"


# (gravity_factor, score_multiplier)
# gravity_factor multiplies the base interval; lower = faster falling pieces.
# score_multiplier scales all earned points.
_DIFFICULTY_PROFILES: dict[Difficulty, tuple[float, float]] = {
    Difficulty.EASY: (1.5, 0.5),
    Difficulty.NORMAL: (1.0, 1.0),
    Difficulty.HARD: (0.6, 2.0),
    Difficulty.INSANE: (0.35, 4.0),
}


def gravity_factor(difficulty: Difficulty) -> float:
    """Return the gravity interval multiplier for ``difficulty`` (lower = faster)."""
    return _DIFFICULTY_PROFILES[difficulty][0]


def score_multiplier(difficulty: Difficulty) -> float:
    """Return the score multiplier for ``difficulty`` (higher = bigger scores)."""
    return _DIFFICULTY_PROFILES[difficulty][1]


def all_difficulties() -> list[Difficulty]:
    """Return the canonical ordered list of difficulties (easy -> insane)."""
    return [Difficulty.EASY, Difficulty.NORMAL, Difficulty.HARD, Difficulty.INSANE]
