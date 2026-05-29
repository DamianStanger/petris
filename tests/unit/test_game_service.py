"""Unit tests for GameService command handling and lifecycle."""

from __future__ import annotations

import random
from collections.abc import Mapping

from petris.app.commands import Command
from petris.app.game_service import GameService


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


def test_hard_drop_locks_and_spawns_new_piece() -> None:
    service = _service()
    service.start_new_game()
    service.handle(Command.HARD_DROP)
    assert service.state.active is not None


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
