"""Scoring, level, and gravity progression rules."""

from __future__ import annotations

from dataclasses import dataclass

from petris.domain.constants import (
    GRAVITY_SECONDS_PER_CELL,
    LINE_SCORES,
    LINES_PER_LEVEL,
    MAX_LEVEL,
)


@dataclass
class ScoreState:
    """Mutable score tracker for a single game session."""

    score: int = 0
    lines_cleared: int = 0
    level: int = 0

    def add_line_clear(self, lines: int) -> int:
        """Apply line clear scoring and level progression. Returns points added."""
        if lines <= 0:
            return 0
        base = LINE_SCORES.get(lines, LINE_SCORES[4])
        points = base * (self.level + 1)
        self.score += points
        self.lines_cleared += lines
        self.level = min(MAX_LEVEL, self.lines_cleared // LINES_PER_LEVEL)
        return points

    def add_soft_drop(self, cells: int) -> None:
        """Award soft-drop points for ``cells`` rows dropped."""
        if cells > 0:
            self.score += cells

    def add_hard_drop(self, cells: int) -> None:
        """Award hard-drop points for ``cells`` rows dropped."""
        if cells > 0:
            self.score += 2 * cells


def gravity_interval(level: int) -> float:
    """Return seconds per row of gravity for the given level."""
    clamped = max(0, min(MAX_LEVEL, level))
    return GRAVITY_SECONDS_PER_CELL[clamped]
