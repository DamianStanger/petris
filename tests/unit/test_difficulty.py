"""Unit tests for the Difficulty enum and helpers."""

from __future__ import annotations

from petris.domain.difficulty import (
    Difficulty,
    all_difficulties,
    gravity_factor,
    score_multiplier,
)


def test_all_difficulties_returns_canonical_order() -> None:
    assert all_difficulties() == [
        Difficulty.EASY,
        Difficulty.NORMAL,
        Difficulty.HARD,
        Difficulty.INSANE,
    ]


def test_gravity_factor_orders_easy_to_insane() -> None:
    easy = gravity_factor(Difficulty.EASY)
    normal = gravity_factor(Difficulty.NORMAL)
    hard = gravity_factor(Difficulty.HARD)
    insane = gravity_factor(Difficulty.INSANE)
    assert easy > normal > hard > insane


def test_score_multiplier_orders_easy_to_insane() -> None:
    assert score_multiplier(Difficulty.EASY) < score_multiplier(Difficulty.NORMAL)
    assert score_multiplier(Difficulty.NORMAL) < score_multiplier(Difficulty.HARD)
    assert score_multiplier(Difficulty.HARD) < score_multiplier(Difficulty.INSANE)
