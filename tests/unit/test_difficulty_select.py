"""Unit tests for the boot-screen difficulty selector."""

from __future__ import annotations

from petris.app.difficulty_select import DifficultySelectState
from petris.domain.difficulty import Difficulty


def test_defaults_to_normal() -> None:
    state = DifficultySelectState()
    assert state.selected is Difficulty.NORMAL


def test_next_and_prev_cycle() -> None:
    state = DifficultySelectState()
    state.next()
    assert state.selected is Difficulty.HARD
    state.next()
    assert state.selected is Difficulty.INSANE
    state.next()
    assert state.selected is Difficulty.EASY
    state.prev()
    assert state.selected is Difficulty.INSANE
