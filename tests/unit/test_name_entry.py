"""Unit tests for the arcade-style 3-letter name entry state."""

from __future__ import annotations

from petris.app.name_entry import ALPHABET, NAME_LENGTH, NameEntryState


def test_default_state_is_three_capital_As_at_cursor_zero() -> None:
    state = NameEntryState()
    assert state.letters == ["A"] * NAME_LENGTH
    assert state.cursor == 0
    assert not state.committed


def test_letter_up_cycles_through_alphabet() -> None:
    state = NameEntryState()
    state.letter_up()
    assert state.letters[0] == "B"
    for _ in range(len(ALPHABET) - 1):
        state.letter_up()
    assert state.letters[0] == "A"


def test_letter_down_wraps_backward() -> None:
    state = NameEntryState()
    state.letter_down()
    assert state.letters[0] == "Z"


def test_cursor_next_clamps_at_end_without_committing() -> None:
    state = NameEntryState()
    state.cursor_next()
    state.cursor_next()
    assert state.cursor == 2
    assert not state.committed
    state.cursor_next()
    assert state.cursor == 2
    assert not state.committed


def test_commit_marks_state_committed() -> None:
    state = NameEntryState()
    state.commit()
    assert state.committed


def test_cursor_prev_clamped_at_zero() -> None:
    state = NameEntryState()
    state.cursor_prev()
    assert state.cursor == 0
    state.cursor_next()
    state.cursor_prev()
    assert state.cursor == 0


def test_name_returns_joined_letters() -> None:
    state = NameEntryState()
    state.letter_up()  # B
    state.cursor_next()
    state.letter_up()
    state.letter_up()  # C
    assert state.name() == "BCA"
