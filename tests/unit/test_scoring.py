"""Unit tests for scoring and gravity progression."""

from __future__ import annotations

import pytest

from petris.domain.constants import GRAVITY_SECONDS_PER_CELL, MAX_LEVEL
from petris.domain.difficulty import Difficulty
from petris.domain.scoring import (
    ScoreState,
    current_gravity,
    gravity_interval,
    speedup_multiplier,
)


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


def test_score_multiplier_scales_line_clear() -> None:
    state = ScoreState(score_multiplier=2.0)
    points = state.add_line_clear(1)
    assert points == 200  # 100 base * 2 multiplier
    assert state.score == 200


def test_score_multiplier_scales_drop_points() -> None:
    state = ScoreState(score_multiplier=3.0)
    state.add_soft_drop(2)  # 2 * 3 = 6
    state.add_hard_drop(2)  # 2 * 2 * 3 = 12
    assert state.score == 18


def test_speedup_multiplier_decays_every_interval() -> None:
    assert speedup_multiplier(0) == 1.0
    assert speedup_multiplier(15) == 1.0
    one = speedup_multiplier(30)
    two = speedup_multiplier(60)
    three = speedup_multiplier(95)
    assert one < 1.0
    assert two < one
    assert three < two


def test_current_gravity_combines_difficulty_and_speedup() -> None:
    base = current_gravity(0, Difficulty.NORMAL, 0.0)
    easier = current_gravity(0, Difficulty.EASY, 0.0)
    harder = current_gravity(0, Difficulty.HARD, 0.0)
    after_speedup = current_gravity(0, Difficulty.NORMAL, 60.0)
    assert easier > base
    assert harder < base
    assert after_speedup < base


def test_combo_starts_inactive_and_first_clear_adds_no_combo_bonus() -> None:
    state = ScoreState()
    assert state.combo == -1
    points = state.add_line_clear(1)
    assert state.combo == 0
    assert state.last_combo_bonus == 0
    assert points == 100  # base only


def test_successive_clearing_locks_grow_combo_bonus() -> None:
    state = ScoreState()
    state.add_line_clear(1)  # combo -> 0, no bonus
    points_second = state.add_line_clear(1)  # combo -> 1, +50 * 1 * 1 = 50 bonus
    assert state.combo == 1
    assert state.last_combo_bonus == 50
    assert points_second == 100 + 50
    points_third = state.add_line_clear(1)  # combo -> 2, +50 * 2 * 1 = 100 bonus
    assert state.combo == 2
    assert state.last_combo_bonus == 100
    assert points_third == 100 + 100


def test_combo_resets_when_a_lock_clears_no_lines() -> None:
    state = ScoreState()
    state.add_line_clear(2)
    state.add_line_clear(1)
    assert state.combo == 1
    state.add_line_clear(0)  # non-clearing lock breaks the streak
    assert state.combo == -1
    assert state.last_combo_bonus == 0
    # Next clear starts a fresh streak with no bonus.
    points = state.add_line_clear(1)
    assert state.combo == 0
    assert points == 100


def test_combo_bonus_scales_with_level_and_multiplier() -> None:
    state = ScoreState(level=2, score_multiplier=2.0)
    # Push lines_cleared high enough that level stays at 2 across calls.
    state.lines_cleared = 20
    state.add_line_clear(1)  # first clear, no combo bonus
    points = state.add_line_clear(1)
    # base = 100 * (level+1) * mult = 100 * 3 * 2 = 600
    # combo = 50 * 1 * 3 * 2 = 300
    assert points == 600 + 300
    assert state.last_combo_bonus == 300
