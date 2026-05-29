"""Scoring, level, and gravity progression rules."""

from __future__ import annotations

from dataclasses import dataclass

from petris.domain.constants import (
    COMBO_BONUS_PER_STEP,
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
    # Running combo total: the sum of lines cleared across every consecutive
    # clearing lock. 0 means no streak is active. A non-clearing lock resets it.
    # A 3-line clear bumps the combo by 3 (so clearing many lines at once is
    # rewarded more heavily than the same lines spread across multiple drops).
    combo: int = 0
    last_combo_bonus: int = 0

    def _scaled(self, points: int) -> int:
        return int(points * self.score_multiplier)

    def add_line_clear(self, lines: int) -> int:
        """Apply line clear scoring and level progression. Returns points added.

        Combo behaviour: each clearing lock adds ``lines`` to the running combo
        counter and awards a bonus proportional to the new combo total. A lock
        that clears no lines resets the combo to 0.
        """
        if lines <= 0:
            self.combo = 0
            self.last_combo_bonus = 0
            return 0
        base = LINE_SCORES.get(lines, LINE_SCORES[4])
        base_points = self._scaled(base * (self.level + 1))
        self.combo += lines
        combo_points = self._scaled(COMBO_BONUS_PER_STEP * self.combo * (self.level + 1))
        self.last_combo_bonus = combo_points
        points = base_points + combo_points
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
