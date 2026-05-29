"""Tetromino definitions and rotation handling."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

Cell = tuple[int, int]  # (row, col) offsets from piece origin


class PieceType(str, Enum):
    """All seven standard tetrominoes."""

    I = "I"
    O = "O"
    T = "T"
    S = "S"
    Z = "Z"
    J = "J"
    L = "L"


# Rotation states are stored as tuples of (row, col) cell offsets.
# Each piece has 4 rotation states (some are repeats for symmetric pieces).
_PIECE_ROTATIONS: dict[PieceType, tuple[tuple[Cell, ...], ...]] = {
    PieceType.I: (
        ((1, 0), (1, 1), (1, 2), (1, 3)),
        ((0, 2), (1, 2), (2, 2), (3, 2)),
        ((2, 0), (2, 1), (2, 2), (2, 3)),
        ((0, 1), (1, 1), (2, 1), (3, 1)),
    ),
    PieceType.O: (
        ((0, 1), (0, 2), (1, 1), (1, 2)),
        ((0, 1), (0, 2), (1, 1), (1, 2)),
        ((0, 1), (0, 2), (1, 1), (1, 2)),
        ((0, 1), (0, 2), (1, 1), (1, 2)),
    ),
    PieceType.T: (
        ((0, 1), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (1, 1), (1, 2), (2, 1)),
        ((1, 0), (1, 1), (1, 2), (2, 1)),
        ((0, 1), (1, 0), (1, 1), (2, 1)),
    ),
    PieceType.S: (
        ((0, 1), (0, 2), (1, 0), (1, 1)),
        ((0, 1), (1, 1), (1, 2), (2, 2)),
        ((1, 1), (1, 2), (2, 0), (2, 1)),
        ((0, 0), (1, 0), (1, 1), (2, 1)),
    ),
    PieceType.Z: (
        ((0, 0), (0, 1), (1, 1), (1, 2)),
        ((0, 2), (1, 1), (1, 2), (2, 1)),
        ((1, 0), (1, 1), (2, 1), (2, 2)),
        ((0, 1), (1, 0), (1, 1), (2, 0)),
    ),
    PieceType.J: (
        ((0, 0), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (0, 2), (1, 1), (2, 1)),
        ((1, 0), (1, 1), (1, 2), (2, 2)),
        ((0, 1), (1, 1), (2, 0), (2, 1)),
    ),
    PieceType.L: (
        ((0, 2), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (1, 1), (2, 1), (2, 2)),
        ((1, 0), (1, 1), (1, 2), (2, 0)),
        ((0, 0), (0, 1), (1, 1), (2, 1)),
    ),
}


def rotation_count(piece_type: PieceType) -> int:
    """Return the number of distinct rotation states stored for a piece (always 4)."""
    return len(_PIECE_ROTATIONS[piece_type])


def piece_cells(piece_type: PieceType, rotation: int) -> tuple[Cell, ...]:
    """Return cell offsets for ``piece_type`` at the given ``rotation`` index."""
    rotations = _PIECE_ROTATIONS[piece_type]
    return rotations[rotation % len(rotations)]


@dataclass(frozen=True)
class ActivePiece:
    """A tetromino positioned on the board."""

    piece_type: PieceType
    row: int
    col: int
    rotation: int = 0

    def cells(self) -> tuple[Cell, ...]:
        """Return absolute (row, col) cells occupied by this piece on the board."""
        offsets = piece_cells(self.piece_type, self.rotation)
        return tuple((self.row + r, self.col + c) for r, c in offsets)

    def moved(self, drow: int, dcol: int) -> ActivePiece:
        """Return a copy translated by (drow, dcol)."""
        return ActivePiece(self.piece_type, self.row + drow, self.col + dcol, self.rotation)

    def rotated(self, direction: int) -> ActivePiece:
        """Return a copy rotated clockwise (direction=1) or counter-clockwise (direction=-1)."""
        new_rotation = (self.rotation + direction) % rotation_count(self.piece_type)
        return ActivePiece(self.piece_type, self.row, self.col, new_rotation)
