"""Scoring, level, and gravity progression rules."""

from __future__ import annotations

from dataclasses import dataclass

from petris.domain.constants import (
    GRAVITY_SECONDS_PER_CELL,
    LINE_SCORES,
    LINES_PER_LEVEL,
    MAX_LEVEL,
    SPEEDUP_FACTOR,
    SPEEDUP_INTERVAL_SECONDS,
)
from petris.domain.difficulty import Difficulty, gravity_factor


@dataclass
class ScoreState:
    """Mutable score tracker for a single game session."""

    score: int = 0
    lines_cleared: int = 0
    level: int = 0
    score_multiplier: float = 1.0

    def _scaled(self, points: int) -> int:
        return int(points * self.score_multiplier)

    def add_line_clear(self, lines: int) -> int:
        """Apply line clear scoring and level progression. Returns points added."""
        if lines <= 0:
            return 0
        base = LINE_SCORES.get(lines, LINE_SCORES[4])
        points = self._scaled(base * (self.level + 1))
        self.score += points
        self.lines_cleared += lines
        self.level = min(MAX_LEVEL, self.lines_cleared // LINES_PER_LEVEL)
        return points

    def add_soft_drop(self, cells: int) -> None:
        """Award soft-drop points for ``cells`` rows dropped."""
        if cells > 0:
            self.score += self._scaled(cells)

    def add_hard_drop(self, cells: int) -> None:
        """Award hard-drop points for ``cells`` rows dropped."""
        if cells > 0:
            self.score += self._scaled(2 * cells)


def gravity_interval(level: int) -> float:
    """Return the base seconds per row of gravity for the given level (no difficulty applied)."""
    clamped = max(0, min(MAX_LEVEL, level))
    return GRAVITY_SECONDS_PER_CELL[clamped]


def speedup_multiplier(elapsed_seconds: float) -> float:
    """Return the cumulative gravity multiplier for ``elapsed_seconds`` of play."""
    if elapsed_seconds <= 0:
        return 1.0
    intervals = int(elapsed_seconds // SPEEDUP_INTERVAL_SECONDS)
    return SPEEDUP_FACTOR**intervals


def current_gravity(level: int, difficulty: Difficulty, elapsed_seconds: float) -> float:
    """Return the effective gravity interval given level, difficulty, and elapsed-time speedup."""
    return (
        gravity_interval(level) * gravity_factor(difficulty) * speedup_multiplier(elapsed_seconds)
    )
