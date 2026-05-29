"""Unit tests for the AppController state machine."""

from __future__ import annotations

import random
from collections.abc import Mapping

from petris.app.app_controller import AppController, AppMode
from petris.app.commands import Command
from petris.app.game_service import GameService


class InMemoryHighscores:
    def __init__(self, initial: list[Mapping[str, object]] | None = None) -> None:
        self.saved: list[Mapping[str, object]] | None = None
        self._data = list(initial or [])

    def load(self) -> list[Mapping[str, object]]:
        return list(self._data)

    def save(self, entries: list[Mapping[str, object]]) -> None:
        self.saved = list(entries)
        self._data = list(entries)


def _controller(seed: int = 0) -> AppController:
    storage = InMemoryHighscores()
    service = GameService(highscores=storage, rng=random.Random(seed))
    return AppController(game=service)


def test_initial_mode_is_boot_highscores_with_snapshot() -> None:
    controller = _controller()
    assert controller.mode is AppMode.BOOT_HIGHSCORES
    assert controller.highscores_snapshot == []
    assert not controller.should_exit


def test_confirm_on_boot_starts_a_game() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    assert controller.mode is AppMode.PLAYING
    assert controller.game.state.active is not None


def test_quit_request_opens_confirm_dialog_from_boot() -> None:
    controller = _controller()
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.QUIT_CONFIRM
    assert controller.quit_confirm.yes_selected is False  # default safe


def test_quit_confirm_no_returns_to_previous_mode() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)  # PLAYING
    controller.handle(Command.QUIT_REQUEST)  # QUIT_CONFIRM
    controller.handle(Command.CONFIRM)  # selection still No
    assert controller.mode is AppMode.PLAYING


def test_quit_confirm_yes_exits() -> None:
    controller = _controller()
    controller.handle(Command.QUIT_REQUEST)
    controller.handle(Command.MOVE_RIGHT)  # toggle to Yes
    assert controller.quit_confirm.yes_selected
    controller.handle(Command.CONFIRM)
    assert controller.mode is AppMode.EXITING
    assert controller.should_exit


def test_quit_confirm_cancel_returns_to_previous_mode() -> None:
    controller = _controller()
    controller.handle(Command.QUIT_REQUEST)
    controller.handle(Command.CANCEL)
    assert controller.mode is AppMode.BOOT_HIGHSCORES


def test_quit_request_twice_force_exits() -> None:
    controller = _controller()
    controller.handle(Command.QUIT_REQUEST)
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.EXITING


def test_pause_during_playing_transitions_to_paused_and_back() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.handle(Command.PAUSE)
    assert controller.mode is AppMode.PAUSED
    controller.handle(Command.PAUSE)
    assert controller.mode is AppMode.PLAYING


def test_pause_screen_can_open_quit_confirm() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.handle(Command.PAUSE)
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.QUIT_CONFIRM
    controller.handle(Command.CANCEL)
    assert controller.mode is AppMode.PAUSED


def test_game_over_with_qualifying_score_enters_name_entry() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.game.state.score.score = 500
    controller.game.state.game_over = True
    controller.tick(0.1)
    assert controller.mode is AppMode.NAME_ENTRY


def test_game_over_without_qualifying_score_returns_to_boot() -> None:
    storage = InMemoryHighscores(initial=[{"name": "TOP", "score": 9999}] * 10)
    service = GameService(highscores=storage, rng=random.Random(0))
    controller = AppController(game=service)
    controller.handle(Command.CONFIRM)
    controller.game.state.game_over = True
    controller.tick(0.1)
    assert controller.mode is AppMode.BOOT_HIGHSCORES


def test_name_entry_flow_persists_score_and_returns_to_boot() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.game.state.score.score = 250
    controller.game.state.game_over = True
    controller.tick(0.0)
    assert controller.mode is AppMode.NAME_ENTRY
    # Choose name "BAA" then confirm at the end.
    controller.handle(Command.ROTATE_CCW)  # letter_up -> B
    controller.handle(Command.MOVE_RIGHT)
    controller.handle(Command.MOVE_RIGHT)
    controller.handle(Command.CONFIRM)  # commit final slot
    assert controller.mode is AppMode.BOOT_HIGHSCORES
    saved = controller.game.highscores.load()
    assert any(entry["name"] == "BAA" and entry["score"] == 250 for entry in saved)


def test_name_entry_cancel_skips_save() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.game.state.score.score = 200
    controller.game.state.game_over = True
    controller.tick(0.0)
    controller.handle(Command.CANCEL)
    assert controller.mode is AppMode.BOOT_HIGHSCORES


def test_name_entry_quit_opens_confirm() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.game.state.score.score = 200
    controller.game.state.game_over = True
    controller.tick(0.0)
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.QUIT_CONFIRM


def test_letter_cycling_keys_in_name_entry() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.game.state.score.score = 200
    controller.game.state.game_over = True
    controller.tick(0.0)
    controller.handle(Command.SOFT_DROP)  # letter_down -> Z
    assert controller.name_entry.letters[0] == "Z"
    controller.handle(Command.HARD_DROP)  # letter_up -> A
    assert controller.name_entry.letters[0] == "A"
    controller.handle(Command.MOVE_LEFT)
    assert controller.name_entry.cursor == 0  # clamped


def test_tick_noop_when_not_playing() -> None:
    controller = _controller()
    controller.tick(1.0)  # BOOT_HIGHSCORES
    assert controller.mode is AppMode.BOOT_HIGHSCORES
    controller.handle(Command.CONFIRM)
    controller.handle(Command.PAUSE)
    score_before = controller.game.state.score.score
    controller.tick(1.0)
    assert controller.game.state.score.score == score_before


def test_boot_hard_drop_also_starts_game() -> None:
    controller = _controller()
    controller.handle(Command.HARD_DROP)
    assert controller.mode is AppMode.PLAYING
