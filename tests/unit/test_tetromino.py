"""Unit tests for tetromino definitions and ActivePiece behavior."""

from __future__ import annotations

import pytest

from petris.domain.tetromino import (
    ActivePiece,
    PieceType,
    piece_cells,
    rotation_count,
)


@pytest.mark.parametrize("piece_type", list(PieceType))
def test_each_piece_has_four_rotations_with_four_cells(piece_type: PieceType) -> None:
    assert rotation_count(piece_type) == 4
    for rotation in range(4):
        cells = piece_cells(piece_type, rotation)
        assert len(cells) == 4
        assert len(set(cells)) == 4


def test_piece_cells_rotation_wraps() -> None:
    assert piece_cells(PieceType.T, 0) == piece_cells(PieceType.T, 4)


def test_active_piece_absolute_cells_translate_origin() -> None:
    piece = ActivePiece(PieceType.O, row=5, col=4)
    cells = piece.cells()
    assert (5, 5) in cells
    assert (6, 6) in cells


def test_active_piece_moved_returns_new_piece_unchanged_source() -> None:
    original = ActivePiece(PieceType.T, row=0, col=0)
    moved = original.moved(1, 2)
    assert moved.row == 1
    assert moved.col == 2
    assert original.row == 0
    assert original.col == 0


def test_active_piece_rotated_cw_and_ccw() -> None:
    piece = ActivePiece(PieceType.T, row=0, col=0)
    assert piece.rotated(1).rotation == 1
    assert piece.rotated(-1).rotation == 3
