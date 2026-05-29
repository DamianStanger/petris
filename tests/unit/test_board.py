"""Unit tests for the Board model."""

from __future__ import annotations

from petris.domain.board import Board
from petris.domain.tetromino import ActivePiece, PieceType


def test_default_board_dimensions_and_emptiness() -> None:
    board = Board()
    assert board.width == 10
    assert board.height == 20
    assert all(cell is None for row in board.cells for cell in row)


def test_in_bounds_detection() -> None:
    board = Board()
    assert board.in_bounds(0, 0)
    assert board.in_bounds(19, 9)
    assert not board.in_bounds(-1, 0)
    assert not board.in_bounds(20, 0)
    assert not board.in_bounds(0, -1)
    assert not board.in_bounds(0, 10)


def test_can_place_rejects_out_of_bounds_piece() -> None:
    board = Board()
    piece = ActivePiece(PieceType.O, row=19, col=8)
    assert not board.can_place(piece)


def test_can_place_rejects_overlap() -> None:
    board = Board()
    settled = ActivePiece(PieceType.O, row=18, col=4)
    board.lock_piece(settled)
    overlapping = ActivePiece(PieceType.O, row=18, col=4)
    assert not board.can_place(overlapping)


def test_lock_piece_writes_cells() -> None:
    board = Board()
    piece = ActivePiece(PieceType.T, row=0, col=0)
    board.lock_piece(piece)
    for r, c in piece.cells():
        assert board.cells[r][c] is PieceType.T


def test_clear_full_lines_removes_completed_rows_and_returns_count() -> None:
    board = Board()
    bottom = board.height - 1
    board.cells[bottom] = [PieceType.I] * board.width
    board.cells[bottom - 1] = [PieceType.I] * board.width
    board.cells[bottom - 2][0] = PieceType.T
    cleared = board.clear_full_lines()
    assert cleared == 2
    # The lone T cell drops down to the new bottom row.
    assert board.cells[bottom][0] is PieceType.T
    # Other bottom-row cells are empty.
    assert all(cell is None for cell in board.cells[bottom][1:])
    # Two new empty rows have appeared at the top.
    assert all(cell is None for cell in board.cells[0])
    assert all(cell is None for cell in board.cells[1])


def test_clear_full_lines_returns_zero_when_nothing_full() -> None:
    board = Board()
    assert board.clear_full_lines() == 0


def test_is_empty_for_in_and_out_of_bounds() -> None:
    board = Board()
    assert board.is_empty(0, 0)
    board.cells[0][0] = PieceType.I
    assert not board.is_empty(0, 0)
    assert not board.is_empty(-1, 0)
