"""Board representation and operations for collision, locking, and line clearing."""

from __future__ import annotations

from dataclasses import dataclass, field

from petris.domain.constants import BOARD_HEIGHT, BOARD_WIDTH
from petris.domain.tetromino import ActivePiece, PieceType


@dataclass
class Board:
    """A fixed-size board of cells. Each cell is either None (empty) or a PieceType."""

    width: int = BOARD_WIDTH
    height: int = BOARD_HEIGHT
    cells: list[list[PieceType | None]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.cells:
            self.cells = [[None] * self.width for _ in range(self.height)]

    def in_bounds(self, row: int, col: int) -> bool:
        """Return True if (row, col) is within the playable area."""
        return 0 <= row < self.height and 0 <= col < self.width

    def is_empty(self, row: int, col: int) -> bool:
        """Return True if a cell is in bounds and currently empty."""
        return self.in_bounds(row, col) and self.cells[row][col] is None

    def can_place(self, piece: ActivePiece) -> bool:
        """Return True if ``piece`` fits without overlapping or leaving the board."""
        for row, col in piece.cells():
            if not self.in_bounds(row, col):
                return False
            if self.cells[row][col] is not None:
                return False
        return True

    def lock_piece(self, piece: ActivePiece) -> None:
        """Write ``piece`` cells into the board permanently."""
        for row, col in piece.cells():
            self.cells[row][col] = piece.piece_type

    def clear_full_lines(self) -> int:
        """Remove any full rows from the board and return the number cleared."""
        retained = [row for row in self.cells if any(cell is None for cell in row)]
        cleared = self.height - len(retained)
        if cleared == 0:
            return 0
        empty_rows: list[list[PieceType | None]] = [[None] * self.width for _ in range(cleared)]
        self.cells = empty_rows + retained
        return cleared
