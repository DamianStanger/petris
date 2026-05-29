"""Unit tests for the AppController state machine."""

from __future__ import annotations

import random
from collections.abc import Mapping

from petris.app.app_controller import AppController, AppMode
from petris.app.commands import Command
from petris.app.game_service import GameService
from petris.domain.difficulty import Difficulty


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


def test_confirm_on_boot_opens_difficulty_select() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    assert controller.mode is AppMode.DIFFICULTY_SELECT


def _start_game(controller: AppController) -> None:
    """Convenience: boot -> difficulty select -> confirm into PLAYING."""
    controller.handle(Command.CONFIRM)
    controller.handle(Command.CONFIRM)


def test_quit_request_opens_confirm_dialog_from_boot() -> None:
    controller = _controller()
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.QUIT_CONFIRM
    assert controller.quit_confirm.yes_selected is False  # default safe


def test_quit_confirm_no_returns_to_previous_mode() -> None:
    controller = _controller()
    _start_game(controller)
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
    _start_game(controller)
    controller.handle(Command.PAUSE)
    assert controller.mode is AppMode.PAUSED
    controller.handle(Command.PAUSE)
    assert controller.mode is AppMode.PLAYING


def test_pause_screen_can_open_quit_confirm() -> None:
    controller = _controller()
    _start_game(controller)
    controller.handle(Command.PAUSE)
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.QUIT_CONFIRM
    controller.handle(Command.CANCEL)
    assert controller.mode is AppMode.PAUSED


def test_game_over_with_qualifying_score_enters_name_entry() -> None:
    controller = _controller()
    _start_game(controller)
    controller.game.state.score.score = 500
    controller.game.state.game_over = True
    controller.tick(0.1)
    assert controller.mode is AppMode.NAME_ENTRY


def test_game_over_without_qualifying_score_returns_to_boot() -> None:
    storage = InMemoryHighscores(initial=[{"name": "TOP", "score": 9999}] * 10)
    service = GameService(highscores=storage, rng=random.Random(0))
    controller = AppController(game=service)
    _start_game(controller)
    controller.game.state.game_over = True
    controller.tick(0.1)
    assert controller.mode is AppMode.BOOT_HIGHSCORES


def test_name_entry_flow_persists_score_and_returns_to_boot() -> None:
    controller = _controller()
    _start_game(controller)
    controller.game.state.score.score = 250
    controller.game.state.game_over = True
    controller.tick(0.0)
    assert controller.mode is AppMode.NAME_ENTRY
    # Choose name "BAA" then submit with Enter.
    controller.handle(Command.ROTATE_CW)  # Up: letter_up -> B
    controller.handle(Command.CONFIRM)  # Enter submits immediately
    assert controller.mode is AppMode.BOOT_HIGHSCORES
    saved = controller.game.highscores.load()
    assert any(entry["name"] == "BAA" and entry["score"] == 250 for entry in saved)


def test_name_entry_cancel_skips_save() -> None:
    controller = _controller()
    _start_game(controller)
    controller.game.state.score.score = 200
    controller.game.state.game_over = True
    controller.tick(0.0)
    controller.handle(Command.CANCEL)
    assert controller.mode is AppMode.BOOT_HIGHSCORES


def test_name_entry_quit_opens_confirm() -> None:
    controller = _controller()
    _start_game(controller)
    controller.game.state.score.score = 200
    controller.game.state.game_over = True
    controller.tick(0.0)
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.QUIT_CONFIRM


def test_letter_cycling_keys_in_name_entry() -> None:
    controller = _controller()
    _start_game(controller)
    controller.game.state.score.score = 200
    controller.game.state.game_over = True
    controller.tick(0.0)
    controller.handle(Command.SOFT_DROP)  # Down: letter_down -> Z
    assert controller.name_entry.letters[0] == "Z"
    controller.handle(Command.ROTATE_CW)  # Up: letter_up -> A
    assert controller.name_entry.letters[0] == "A"
    controller.handle(Command.MOVE_LEFT)
    assert controller.name_entry.cursor == 0  # clamped
    controller.handle(Command.MOVE_RIGHT)
    controller.handle(Command.MOVE_RIGHT)
    controller.handle(Command.MOVE_RIGHT)
    assert controller.name_entry.cursor == 2  # clamped at last slot, no auto-commit
    assert controller.mode is AppMode.NAME_ENTRY


def test_tick_noop_when_not_playing() -> None:
    controller = _controller()
    controller.tick(1.0)  # BOOT_HIGHSCORES
    assert controller.mode is AppMode.BOOT_HIGHSCORES
    _start_game(controller)
    controller.handle(Command.PAUSE)
    score_before = controller.game.state.score.score
    controller.tick(1.0)
    assert controller.game.state.score.score == score_before


def test_boot_hard_drop_also_opens_difficulty_select() -> None:
    controller = _controller()
    controller.handle(Command.HARD_DROP)
    assert controller.mode is AppMode.DIFFICULTY_SELECT


def test_difficulty_select_cancel_returns_to_boot() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)  # boot -> difficulty select
    controller.handle(Command.CANCEL)
    assert controller.mode is AppMode.BOOT_HIGHSCORES


def test_difficulty_select_cycle_and_start() -> None:

    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.handle(Command.MOVE_RIGHT)  # NORMAL -> HARD
    controller.handle(Command.CONFIRM)
    assert controller.mode is AppMode.PLAYING
    assert controller.game.state.difficulty is Difficulty.HARD


def test_difficulty_select_quit_opens_confirm() -> None:
    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.handle(Command.QUIT_REQUEST)
    assert controller.mode is AppMode.QUIT_CONFIRM


def test_boot_left_right_cycles_highscore_filter() -> None:

    controller = _controller()
    assert controller.highscore_filter is None
    controller.handle(Command.MOVE_RIGHT)
    assert controller.highscore_filter is Difficulty.EASY
    controller.handle(Command.MOVE_LEFT)
    assert controller.highscore_filter is None
    controller.handle(Command.MOVE_LEFT)
    assert controller.highscore_filter is Difficulty.INSANE


def test_highscores_snapshot_respects_filter() -> None:

    storage = InMemoryHighscores(
        initial=[
            {"name": "EZY", "score": 50, "level": 1, "difficulty": "easy"},
            {"name": "NRM", "score": 100, "level": 2, "difficulty": "normal"},
            {"name": "HRD", "score": 300, "level": 3, "difficulty": "hard"},
        ]
    )
    service = GameService(highscores=storage, rng=random.Random(0))
    controller = AppController(game=service)
    # All by default.
    assert len(controller.highscores_snapshot) == 3
    controller.highscore_filter = Difficulty.HARD
    only_hard = controller.highscores_snapshot
    assert len(only_hard) == 1
    assert only_hard[0]["name"] == "HRD"


def test_name_entry_saves_with_level_and_difficulty() -> None:

    controller = _controller()
    controller.handle(Command.CONFIRM)
    controller.handle(Command.MOVE_RIGHT)  # pick HARD
    controller.handle(Command.CONFIRM)  # start
    controller.game.state.score.score = 1234
    controller.game.state.score.level = 5
    controller.game.state.game_over = True
    controller.tick(0.0)
    # Enter submits the default "AAA" immediately.
    controller.handle(Command.CONFIRM)
    saved = controller.game.highscores.load()
    entry = next(e for e in saved if e["name"] == "AAA")
    assert entry["score"] == 1234
    assert entry["level"] == 5
    assert entry["difficulty"] == Difficulty.HARD.value
