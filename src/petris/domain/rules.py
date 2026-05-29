"""High-level pure rules for advancing a Petris game state."""

from __future__ import annotations

from dataclasses import dataclass, field

from petris.domain.bag import SevenBag
from petris.domain.board import Board
from petris.domain.constants import SPAWN_COLUMN, SPAWN_ROW
from petris.domain.difficulty import Difficulty
from petris.domain.scoring import ScoreState, current_gravity
from petris.domain.tetromino import ActivePiece, PieceType


@dataclass
class GameState:
    """Aggregate game state for a single player."""

    board: Board = field(default_factory=Board)
    score: ScoreState = field(default_factory=ScoreState)
    active: ActivePiece | None = None
    hold: PieceType | None = None
    hold_used: bool = False
    game_over: bool = False
    time_since_gravity: float = 0.0
    difficulty: Difficulty = Difficulty.NORMAL
    elapsed_seconds: float = 0.0
    # Type of the piece that will spawn next (shown in the HUD preview and used
    # by the swap-with-next command). Populated lazily by ``_spawn_from_queue``.
    next: PieceType | None = None


def spawn_piece(state: GameState, piece_type: PieceType) -> bool:
    """Spawn ``piece_type`` at the top of the board.

    Returns True on success, False if spawn position is blocked (game over).
    """
    piece = ActivePiece(piece_type, SPAWN_ROW, SPAWN_COLUMN)
    if not state.board.can_place(piece):
        state.game_over = True
        state.active = None
        return False
    state.active = piece
    state.hold_used = False
    state.time_since_gravity = 0.0
    return True


def try_move(state: GameState, drow: int, dcol: int) -> bool:
    """Attempt to translate the active piece. Returns True on success."""
    if state.active is None:
        return False
    moved = state.active.moved(drow, dcol)
    if not state.board.can_place(moved):
        return False
    state.active = moved
    return True


def try_rotate(state: GameState, direction: int) -> bool:
    """Attempt to rotate the active piece. Returns True on success."""
    if state.active is None:
        return False
    rotated = state.active.rotated(direction)
    if not state.board.can_place(rotated):
        return False
    state.active = rotated
    return True


def soft_drop(state: GameState) -> bool:
    """Drop active piece one row if possible, awarding 1 point. Returns True if moved."""
    if try_move(state, 1, 0):
        state.score.add_soft_drop(1)
        return True
    return False


def hard_drop(state: GameState) -> int:
    """Drop the active piece to its ghost position and award hard-drop points.

    Does NOT lock the piece; the caller decides when to call ``lock_and_advance``.
    Returns the number of cells the piece fell.
    """
    if state.active is None:
        return 0
    cells = 0
    while try_move(state, 1, 0):
        cells += 1
    state.score.add_hard_drop(cells)
    return cells


def piece_is_resting(state: GameState) -> bool:
    """Return True if the active piece cannot move down any further."""
    if state.active is None:
        return False
    return not state.board.can_place(state.active.moved(1, 0))


def _spawn_from_queue(state: GameState, bag: SevenBag) -> bool:
    """Spawn the queued ``state.next`` piece and refill the queue from ``bag``.

    Initialises ``state.next`` on first use so callers don't need to prime it.
    """
    if state.next is None:
        state.next = bag.next_piece()
    upcoming = state.next
    state.next = bag.next_piece()
    return spawn_piece(state, upcoming)


def swap_with_next(state: GameState) -> bool:
    """Swap the active piece's type with ``state.next``, keeping board position.

    Rotation is reset to 0. Returns False (no-op) if there is no active or
    queued piece, if the game is over, or if the swapped piece would collide at
    the current location.
    """
    if state.active is None or state.next is None or state.game_over:
        return False
    candidate = ActivePiece(state.next, state.active.row, state.active.col)
    if not state.board.can_place(candidate):
        return False
    old_type = state.active.piece_type
    state.active = candidate
    state.next = old_type
    return True


def lock_and_advance(state: GameState, bag: SevenBag) -> int:
    """Lock the active piece, clear lines, and spawn the next piece.

    Returns lines cleared on this lock.
    """
    if state.active is None:
        return 0
    state.board.lock_piece(state.active)
    state.active = None
    cleared = state.board.clear_full_lines()
    state.score.add_line_clear(cleared)
    _spawn_from_queue(state, bag)
    return cleared


def apply_gravity(state: GameState, dt_seconds: float, bag: SevenBag) -> int:
    """Advance internal gravity timer by ``dt_seconds`` and apply drops as needed.

    Returns the number of natural-gravity row drops applied. The piece is NOT
    auto-locked when it lands; callers are responsible for invoking
    ``lock_and_advance`` (typically after a short soft-lock-delay window).
    """
    if state.active is None or state.game_over:
        return 0
    state.elapsed_seconds += dt_seconds
    interval = current_gravity(state.score.level, state.difficulty, state.elapsed_seconds)
    state.time_since_gravity += dt_seconds
    drops = 0
    while state.time_since_gravity >= interval and not state.game_over:
        state.time_since_gravity -= interval
        if try_move(state, 1, 0):
            drops += 1
        else:
            state.time_since_gravity = 0.0
            break
    # `bag` is retained in the signature so callers (and tests) need not change
    # even though gravity itself no longer triggers a spawn.
    _ = bag
    return drops


def hold_piece(state: GameState, bag: SevenBag) -> bool:
    """Swap the active piece with the held piece (or stash it if none held).

    Hold can be used once per spawn. Returns True if the swap happened.
    """
    if state.active is None or state.hold_used or state.game_over:
        return False
    current_type = state.active.piece_type
    if state.hold is None:
        state.hold = current_type
        state.active = None
        _spawn_from_queue(state, bag)
    else:
        swapped = state.hold
        state.hold = current_type
        state.active = None
        spawn_piece(state, swapped)
    state.hold_used = True
    return True


def ghost_row(state: GameState) -> int | None:
    """Return the row where the active piece would land if hard-dropped, else None."""
    if state.active is None:
        return None
    piece = state.active
    while True:
        candidate = piece.moved(1, 0)
        if not state.board.can_place(candidate):
            return piece.row
        piece = candidate
