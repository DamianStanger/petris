"""Unit tests for scoring and gravity progression."""

from __future__ import annotations

import pytest

from petris.domain.constants import GRAVITY_SECONDS_PER_CELL, MAX_LEVEL
from petris.domain.scoring import ScoreState, gravity_interval


def test_single_line_clear_awards_base_points() -> None:
    state = ScoreState()
    points = state.add_line_clear(1)
    assert points == 100
    assert state.score == 100
    assert state.lines_cleared == 1


def test_tetris_clear_scales_with_level() -> None:
    state = ScoreState(level=2)
    points = state.add_line_clear(4)
    assert points == 800 * 3
    assert state.score == points


def test_level_progression_after_ten_lines() -> None:
    state = ScoreState()
    for _ in range(3):
        state.add_line_clear(4)
    assert state.level == 1
    assert state.lines_cleared == 12


def test_zero_line_clear_returns_zero() -> None:
    state = ScoreState()
    assert state.add_line_clear(0) == 0
    assert state.score == 0


def test_unusual_line_count_falls_back_to_tetris_score() -> None:
    state = ScoreState()
    assert state.add_line_clear(7) == 800


def test_soft_and_hard_drop_points() -> None:
    state = ScoreState()
    state.add_soft_drop(3)
    state.add_hard_drop(5)
    assert state.score == 3 + 10


def test_soft_and_hard_drop_ignore_non_positive() -> None:
    state = ScoreState()
    state.add_soft_drop(0)
    state.add_hard_drop(-2)
    assert state.score == 0


@pytest.mark.parametrize("level", [0, 5, MAX_LEVEL])
def test_gravity_interval_matches_table(level: int) -> None:
    assert gravity_interval(level) == GRAVITY_SECONDS_PER_CELL[level]


def test_gravity_interval_clamps_out_of_range() -> None:
    assert gravity_interval(-1) == GRAVITY_SECONDS_PER_CELL[0]
    assert gravity_interval(100) == GRAVITY_SECONDS_PER_CELL[MAX_LEVEL]


def test_level_clamps_at_max() -> None:
    state = ScoreState()
    state.lines_cleared = 9_999
    state.add_line_clear(1)
    assert state.level == MAX_LEVEL
