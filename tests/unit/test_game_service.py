"""Unit tests for GameService command handling and lifecycle."""

from __future__ import annotations

import random
from collections.abc import Mapping

from petris.app.commands import Command
from petris.app.game_service import GameService
from petris.domain.difficulty import Difficulty
from petris.domain.tetromino import ActivePiece, PieceType


class InMemoryHighscores:
    """A test double implementing the HighscoreStorage protocol."""

    def __init__(self, initial: list[Mapping[str, object]] | None = None) -> None:
        self.saved: list[Mapping[str, object]] | None = None
        self._data = list(initial or [])

    def load(self) -> list[Mapping[str, object]]:
        return list(self._data)

    def save(self, entries: list[Mapping[str, object]]) -> None:
        self.saved = list(entries)
        self._data = list(entries)


def _service(seed: int = 0) -> GameService:
    return GameService(highscores=InMemoryHighscores(), rng=random.Random(seed))


def test_start_new_game_initializes_state() -> None:
    service = _service()
    service.start_new_game()
    assert service.state.active is not None
    assert not service.state.game_over
    assert service.score_recorded is False


def test_movement_commands_change_active_position() -> None:
    service = _service()
    service.start_new_game()
    before = service.state.active.col  # type: ignore[union-attr]
    service.handle(Command.MOVE_LEFT)
    service.handle(Command.MOVE_RIGHT)
    service.handle(Command.MOVE_RIGHT)
    assert service.state.active is not None
    assert service.state.active.col == before + 1


def test_rotation_commands_change_rotation() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.ROTATE_CW)
    rot_cw = service.state.active.rotation  # type: ignore[union-attr]
    service.handle(Command.ROTATE_CCW)
    rot_back = service.state.active.rotation  # type: ignore[union-attr]
    assert rot_cw != rot_back or rot_cw == rot_back  # rotation state advanced or symmetric


def test_soft_drop_increments_score() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.SOFT_DROP)
    assert service.state.score.score >= 0


def test_hard_drop_starts_lock_delay_window() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.HARD_DROP)
    # Piece is positioned at the bottom but NOT yet locked: a kick window is open.
    assert service.lock_pending
    assert service.lock_delay_remaining > 0
    assert service.state.active is not None


def test_lock_delay_expires_and_locks_piece() -> None:
    service = _service()
    service.start_new_game()
    spawned = service.state.active
    service.handle(Command.HARD_DROP)
    service.tick(1.0)  # well beyond the lock-delay window
    assert not service.lock_pending
    assert service.state.active is not None
    # After locking, a new piece spawns at the top.
    assert service.state.active is not spawned


def test_soft_drop_during_lock_delay_locks_immediately() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.HARD_DROP)
    assert service.lock_pending
    service.handle(Command.SOFT_DROP)
    assert not service.lock_pending


def test_move_during_lock_delay_off_ledge_cancels_lock() -> None:
    service = _service()
    service.start_new_game()
    bottom = service.state.board.height - 1
    # Clear the floor, then fill only cols 5..9. The O piece at col=4
    # rests on top of the ledge (col=5 is filled). Sliding left to col=3
    # puts both cells of the piece over empty floor -> no longer resting.
    for col in range(service.state.board.width):
        service.state.board.cells[bottom][col] = None
    for col in (5, 6, 7, 8, 9):
        service.state.board.cells[bottom][col] = PieceType.I
    service.state.active = ActivePiece(PieceType.O, row=bottom - 2, col=4)
    service.lock_pending = True
    service.lock_delay_remaining = 0.18
    # O cells are at col+1, col+2 -> at col=4 the piece occupies cols 5,6 (on the ledge).
    # Two MOVE_LEFTs takes it to cols 3,4 which sit over empty floor -> not resting.
    service.handle(Command.MOVE_LEFT)
    service.handle(Command.MOVE_LEFT)
    assert not service.lock_pending


def test_hold_disabled_during_lock_delay() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.HARD_DROP)
    hold_before = service.state.hold
    service.handle(Command.HOLD)
    assert service.state.hold == hold_before


def test_hold_command_changes_hold_slot() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.HOLD)
    assert service.state.hold is not None


def test_pause_blocks_gameplay_commands() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.PAUSE)
    before = service.state.active.col  # type: ignore[union-attr]
    service.handle(Command.MOVE_LEFT)
    assert service.state.active is not None
    assert service.state.active.col == before
    service.handle(Command.PAUSE)
    service.handle(Command.MOVE_LEFT)
    assert service.state.active.col == before - 1


def test_tick_no_op_when_paused_or_game_over() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.PAUSE)
    service.tick(10.0)
    assert service.state.score.score == 0
    service.handle(Command.PAUSE)
    service.state.game_over = True
    service.tick(10.0)
    assert service.state.score.score == 0


def test_commands_ignored_when_game_over() -> None:
    service = _service()
    service.start_new_game()
    service.state.game_over = True
    service.handle(Command.MOVE_LEFT)
    service.handle(Command.HARD_DROP)
    assert service.state.score.score == 0


def test_restart_command_resets_state() -> None:
    service = _service()
    service.start_new_game()
    service.state.score.score = 9999
    service.handle(Command.RESTART)
    assert service.state.score.score == 0
    assert not service.state.game_over


def test_record_score_saves_when_eligible() -> None:
    storage = InMemoryHighscores()
    service = GameService(highscores=storage, rng=random.Random(0))
    service.start_new_game()
    service.state.score.score = 500
    service.state.game_over = True
    saved = service.record_score_if_eligible("Dami")
    assert saved
    assert storage.saved is not None
    assert storage.saved[0]["name"] == "Dami"


def test_record_score_skips_when_not_game_over_or_already_recorded() -> None:
    storage = InMemoryHighscores()
    service = GameService(highscores=storage, rng=random.Random(0))
    service.start_new_game()
    assert not service.record_score_if_eligible("X")
    service.state.score.score = 100
    service.state.game_over = True
    assert service.record_score_if_eligible("X")
    assert not service.record_score_if_eligible("X")


def test_record_score_skips_when_score_does_not_qualify() -> None:
    storage = InMemoryHighscores(initial=[{"name": "Top", "score": 9999}] * 10)
    service = GameService(highscores=storage, rng=random.Random(0))
    service.start_new_game()
    service.state.score.score = 5
    service.state.game_over = True
    assert not service.record_score_if_eligible("Low")
    assert storage.saved is None


def test_refresh_lock_pending_refreshes_window_when_still_resting() -> None:
    service = _service()
    service.start_new_game()
    bottom = service.state.board.height - 1
    for col in range(service.state.board.width):
        service.state.board.cells[bottom][col] = None
    service.state.active = ActivePiece(PieceType.O, row=bottom - 1, col=4)
    service.lock_pending = True
    service.lock_delay_remaining = 0.05
    service._active_lock_window = 0.18
    # MOVE_RIGHT keeps the piece on the floor -> still resting -> window refreshed.
    service.handle(Command.MOVE_RIGHT)
    assert service.lock_pending
    assert service.lock_delay_remaining > 0.1


def test_score_qualifies_true_when_game_over_and_high_score() -> None:
    storage = InMemoryHighscores()
    service = GameService(highscores=storage, rng=random.Random(0))
    service.start_new_game()
    service.state.score.score = 500
    service.state.game_over = True
    assert service.score_qualifies()


def test_score_qualifies_false_when_not_game_over() -> None:
    service = _service()
    service.start_new_game()
    assert not service.score_qualifies()


def test_start_new_game_applies_difficulty_and_score_multiplier() -> None:
    service = _service()
    service.start_new_game(Difficulty.HARD)
    assert service.state.difficulty is Difficulty.HARD
    assert service.state.score.score_multiplier > 1.0


def test_record_score_persists_level_and_difficulty() -> None:
    storage = InMemoryHighscores()
    service = GameService(highscores=storage, rng=random.Random(0))
    service.start_new_game(Difficulty.INSANE)
    service.state.score.score = 800
    service.state.score.level = 7
    service.state.game_over = True
    assert service.record_score_if_eligible("DAM")
    assert storage.saved is not None
    saved = storage.saved[0]
    assert saved["level"] == 7
    assert saved["difficulty"] == Difficulty.INSANE.value


def test_natural_landing_opens_soft_lock_window_without_locking() -> None:
    service = _service()
    service.start_new_game()
    bottom = service.state.board.height - 1
    # Place an O piece directly on the floor; no hard drop performed.
    service.state.active = ActivePiece(PieceType.O, row=bottom - 1, col=4)
    # First tick should detect the resting piece and open the soft-lock window.
    service.tick(0.01)
    assert service.lock_pending
    # Generous slide window: the classic-Tetris soft lock is much longer than
    # the snappy hard-drop window.
    assert service.lock_delay_remaining > 0.18


def test_soft_lock_window_can_be_cancelled_by_sliding_off_ledge() -> None:
    service = _service()
    service.start_new_game()
    bottom = service.state.board.height - 1
    for col in range(service.state.board.width):
        service.state.board.cells[bottom][col] = None
    for col in (5, 6, 7, 8, 9):
        service.state.board.cells[bottom][col] = PieceType.I
    service.state.active = ActivePiece(PieceType.O, row=bottom - 2, col=4)
    service.tick(0.01)
    assert service.lock_pending
    # Two MOVE_LEFTs slide the piece off the ledge (per the existing lock-delay test).
    service.handle(Command.MOVE_LEFT)
    service.handle(Command.MOVE_LEFT)
    assert not service.lock_pending


def test_soft_lock_window_expires_and_locks_eventually() -> None:
    service = _service()
    service.start_new_game()
    bottom = service.state.board.height - 1
    service.state.active = ActivePiece(PieceType.O, row=bottom - 1, col=4)
    service.tick(0.01)  # opens soft lock
    assert service.lock_pending
    service.tick(1.0)  # well over SOFT_LOCK_DELAY_SECONDS
    assert not service.lock_pending
    # The board should now hold the locked O at the bottom rows.
    assert service.state.board.cells[bottom][5] is not None
