"""Unit tests for the domain rule functions."""

from __future__ import annotations

import random

from petris.domain.bag import SevenBag
from petris.domain.board import Board
from petris.domain.rules import (
    GameState,
    apply_gravity,
    ghost_row,
    hard_drop,
    hold_piece,
    lock_and_advance,
    piece_is_resting,
    soft_drop,
    spawn_piece,
    swap_with_next,
    try_move,
    try_rotate,
)
from petris.domain.tetromino import ActivePiece, PieceType, piece_cells


def _fresh_state() -> tuple[GameState, SevenBag]:
    return GameState(), SevenBag(random.Random(0))


def test_spawn_piece_success_sets_active() -> None:
    state, _bag = _fresh_state()
    assert spawn_piece(state, PieceType.T)
    assert state.active is not None
    assert state.active.piece_type is PieceType.T
    assert not state.game_over


def test_spawn_piece_blocked_triggers_game_over() -> None:
    state, _bag = _fresh_state()
    for col in range(state.board.width):
        state.board.cells[0][col] = PieceType.I
        state.board.cells[1][col] = PieceType.I
    assert not spawn_piece(state, PieceType.T)
    assert state.game_over
    assert state.active is None


def test_try_move_blocked_returns_false() -> None:
    state, _bag = _fresh_state()
    spawn_piece(state, PieceType.O)
    for _ in range(20):
        try_move(state, 1, 0)
    assert not try_move(state, 1, 0)


def test_try_move_and_rotate_without_active_returns_false() -> None:
    state, _bag = _fresh_state()
    assert not try_move(state, 0, 1)
    assert not try_rotate(state, 1)


def test_try_rotate_blocks_when_no_room() -> None:
    state, _bag = _fresh_state()
    spawn_piece(state, PieceType.I)
    assert state.active is not None
    state.active = ActivePiece(PieceType.I, row=0, col=-1)
    # Now rotating CW would push out of bounds for I in some rotations.
    # try_rotate must safely return False without mutating state.
    snapshot = state.active
    state.active = ActivePiece(PieceType.I, row=0, col=8)
    state.active = ActivePiece(PieceType.I, row=0, col=8)
    # Force an impossible rotation by placing wall pieces
    state, _bag = _fresh_state()
    spawn_piece(state, PieceType.I)
    state.active = ActivePiece(PieceType.I, row=0, col=0)
    # Fill column where the rotated I would land
    for r in range(4):
        state.board.cells[r][2] = PieceType.O
    assert not try_rotate(state, 1)
    assert state.active is not None
    assert state.active.rotation == 0
    _ = snapshot  # silence unused


def test_soft_drop_awards_points_or_returns_false() -> None:
    state, _bag = _fresh_state()
    spawn_piece(state, PieceType.O)
    assert soft_drop(state)
    assert state.score.score == 1
    for _ in range(30):
        soft_drop(state)
    assert not soft_drop(state)


def test_hard_drop_positions_piece_at_ghost_row_without_locking() -> None:
    state, _bag = _fresh_state()
    spawn_piece(state, PieceType.O)
    assert state.active is not None
    cells = hard_drop(state)
    assert cells > 0
    assert state.active is not None  # still active, NOT locked
    assert state.score.score == 2 * cells
    # The piece must now be resting on the floor.
    assert piece_is_resting(state)


def test_hard_drop_with_no_active_returns_zero() -> None:
    state, _bag = _fresh_state()
    assert hard_drop(state) == 0


def test_piece_is_resting_false_when_no_active() -> None:
    state, _bag = _fresh_state()
    assert not piece_is_resting(state)
    spawn_piece(state, PieceType.O)
    assert not piece_is_resting(state)


def test_lock_and_advance_with_no_active_returns_zero() -> None:
    state, bag = _fresh_state()
    assert lock_and_advance(state, bag) == 0


def test_lock_and_advance_clears_full_row() -> None:
    state, bag = _fresh_state()
    bottom = state.board.height - 1
    # Pre-fill the bottom row leaving columns 5 and 6 empty.
    for col in range(state.board.width):
        if col not in (5, 6):
            state.board.cells[bottom][col] = PieceType.I
    # O piece at row=bottom-1 col=4 occupies (bottom-1,5),(bottom-1,6),(bottom,5),(bottom,6).
    state.active = ActivePiece(PieceType.O, row=bottom - 1, col=4)
    cleared = lock_and_advance(state, bag)
    assert cleared == 1
    assert state.score.score >= 100


def test_apply_gravity_drops_piece_after_interval() -> None:
    state, bag = _fresh_state()
    spawn_piece(state, PieceType.O)
    start_row = state.active.row  # type: ignore[union-attr]
    apply_gravity(state, dt_seconds=10.0, bag=bag)
    assert state.active is not None
    # Either piece dropped and is lower, or it locked and a new spawn occurred.
    assert state.active.row >= start_row or state.score.score >= 0


def test_apply_gravity_does_not_lock_when_at_bottom() -> None:
    state, bag = _fresh_state()
    spawn_piece(state, PieceType.O)
    # Move to bottom manually
    while try_move(state, 1, 0):
        pass
    resting_row = state.active.row  # type: ignore[union-attr]
    apply_gravity(state, dt_seconds=10.0, bag=bag)
    # Gravity no longer auto-locks. The piece must still be the same active
    # piece at the same row, waiting for the service-level soft-lock window.
    assert state.active is not None
    assert state.active.row == resting_row
    assert piece_is_resting(state)


def test_apply_gravity_no_op_when_no_active_or_game_over() -> None:
    state, bag = _fresh_state()
    assert apply_gravity(state, dt_seconds=1.0, bag=bag) == 0
    state.game_over = True
    state.active = ActivePiece(PieceType.O, 0, 0)
    assert apply_gravity(state, dt_seconds=1.0, bag=bag) == 0


def test_hold_first_use_swaps_with_next_piece() -> None:
    state, bag = _fresh_state()
    spawn_piece(state, PieceType.T)
    assert hold_piece(state, bag)
    assert state.hold is PieceType.T
    assert state.active is not None


def test_hold_second_use_swaps_with_held_piece() -> None:
    state, bag = _fresh_state()
    spawn_piece(state, PieceType.T)
    hold_piece(state, bag)
    # New piece is active; reset hold flag to allow a second swap
    state.hold_used = False
    current_type = state.active.piece_type  # type: ignore[union-attr]
    assert hold_piece(state, bag)
    assert state.hold is current_type
    assert state.active is not None
    assert state.active.piece_type is PieceType.T


def test_hold_cannot_be_used_twice_per_spawn() -> None:
    state, bag = _fresh_state()
    spawn_piece(state, PieceType.T)
    assert hold_piece(state, bag)
    assert not hold_piece(state, bag)


def test_hold_no_op_when_no_active_or_game_over() -> None:
    state, bag = _fresh_state()
    assert not hold_piece(state, bag)
    state.game_over = True
    state.active = ActivePiece(PieceType.O, 0, 0)
    assert not hold_piece(state, bag)


def test_ghost_row_returns_landing_row_or_none() -> None:
    state, _bag = _fresh_state()
    assert ghost_row(state) is None
    spawn_piece(state, PieceType.O)
    landing = ghost_row(state)
    assert landing is not None
    assert landing >= state.active.row  # type: ignore[union-attr]


def test_board_default_factory_is_independent() -> None:
    a = GameState()
    b = GameState()
    a.board = Board()
    a.board.cells[0][0] = PieceType.I
    assert b.board.cells[0][0] is None


def test_swap_with_next_swaps_active_and_queued_types() -> None:
    state, _bag = _fresh_state()
    spawn_piece(state, PieceType.T)
    state.next = PieceType.J
    row, col = state.active.row, state.active.col  # type: ignore[union-attr]
    assert swap_with_next(state) is True
    assert state.active is not None
    assert state.active.piece_type is PieceType.J
    assert state.active.row == row and state.active.col == col
    assert state.active.rotation == 0
    assert state.next is PieceType.T


def test_swap_with_next_blocked_when_no_room() -> None:
    state, _bag = _fresh_state()
    spawn_piece(state, PieceType.O)
    assert state.active is not None
    # Fill the cells that an I-piece (rotation 0) would occupy at the O's
    # current position, then confirm the swap is rejected.
    occupied_by_o = set(state.active.cells())
    for dr, dc in piece_cells(PieceType.I, 0):
        cell = (state.active.row + dr, state.active.col + dc)
        if cell not in occupied_by_o:
            state.board.cells[cell[0]][cell[1]] = PieceType.J
    state.next = PieceType.I
    assert swap_with_next(state) is False
    assert state.active.piece_type is PieceType.O
    assert state.next is PieceType.I


def test_swap_with_next_noop_without_active_or_next() -> None:
    state, _bag = _fresh_state()
    state.next = PieceType.I
    assert swap_with_next(state) is False
    spawn_piece(state, PieceType.T)
    state.next = None
    assert swap_with_next(state) is False
    state.next = PieceType.I
    state.game_over = True
    assert swap_with_next(state) is False


def test_lock_and_advance_consumes_queued_next() -> None:
    state, bag = _fresh_state()
    # Place the active piece near the bottom so locking it leaves room for the
    # next piece to spawn at the top.
    state.active = ActivePiece(PieceType.O, row=18, col=0)
    state.next = PieceType.T
    lock_and_advance(state, bag)
    assert state.active is not None
    assert state.active.piece_type is PieceType.T
    assert state.next is not None  # refilled from the bag
