"""High-level application controller wrapping screens and the game service."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum

from petris.app.commands import Command
from petris.app.difficulty_select import DifficultySelectState
from petris.app.game_service import GameService
from petris.app.highscores import filter_by_difficulty
from petris.app.name_entry import NameEntryState
from petris.domain.difficulty import Difficulty, all_difficulties


class AppMode(str, Enum):
    """Top-level UI/state modes."""

    BOOT_HIGHSCORES = "boot_highscores"
    DIFFICULTY_SELECT = "difficulty_select"
    PLAYING = "playing"
    PAUSED = "paused"
    QUIT_CONFIRM = "quit_confirm"
    NAME_ENTRY = "name_entry"
    EXITING = "exiting"


@dataclass
class QuitConfirmState:
    """A two-choice Yes/No dialog. Defaults to No for safety."""

    yes_selected: bool = False

    def toggle(self) -> None:
        self.yes_selected = not self.yes_selected


# Boot-screen filter cursor cycles through: All, then each difficulty.
_FILTER_CYCLE: list[Difficulty | None] = [None, *all_difficulties()]


@dataclass
class AppController:
    """Top-level state machine that coordinates screens and the game session."""

    game: GameService
    mode: AppMode = AppMode.BOOT_HIGHSCORES
    name_entry: NameEntryState = field(default_factory=NameEntryState)
    quit_confirm: QuitConfirmState = field(default_factory=QuitConfirmState)
    difficulty_select: DifficultySelectState = field(default_factory=DifficultySelectState)
    highscore_filter: Difficulty | None = None
    _previous_mode: AppMode = AppMode.BOOT_HIGHSCORES
    _highscores_snapshot: list[Mapping[str, object]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._highscores_snapshot = self.game.highscores.load()

    @property
    def highscores_snapshot(self) -> list[Mapping[str, object]]:
        """Return the loaded highscores filtered by the current filter selection."""
        return list(filter_by_difficulty(list(self._highscores_snapshot), self.highscore_filter))

    @property
    def should_exit(self) -> bool:
        return self.mode is AppMode.EXITING

    # ------------------------------------------------------------------ commands

    def handle(self, command: Command) -> None:
        """Route a player command according to the current mode."""
        if self.mode is AppMode.BOOT_HIGHSCORES:
            self._handle_boot(command)
        elif self.mode is AppMode.DIFFICULTY_SELECT:
            self._handle_difficulty_select(command)
        elif self.mode is AppMode.PLAYING:
            self._handle_playing(command)
        elif self.mode is AppMode.PAUSED:
            self._handle_paused(command)
        elif self.mode is AppMode.QUIT_CONFIRM:
            self._handle_quit_confirm(command)
        elif self.mode is AppMode.NAME_ENTRY:
            self._handle_name_entry(command)

    def tick(self, dt_seconds: float) -> None:
        """Advance the gameplay clock if currently playing."""
        if self.mode is AppMode.PLAYING:
            self.game.tick(dt_seconds)
            if self.game.state.game_over:
                self._enter_post_game()

    # ------------------------------------------------------------------ helpers

    def _refresh_highscores(self) -> None:
        self._highscores_snapshot = self.game.highscores.load()

    def _enter_post_game(self) -> None:
        if self.game.score_qualifies():
            self.name_entry = NameEntryState()
            self.mode = AppMode.NAME_ENTRY
        else:
            self._refresh_highscores()
            self.mode = AppMode.BOOT_HIGHSCORES

    def _open_difficulty_select(self) -> None:
        self.difficulty_select = DifficultySelectState()
        self.mode = AppMode.DIFFICULTY_SELECT

    def _start_new_game(self, difficulty: Difficulty) -> None:
        self.game.start_new_game(difficulty)
        self.mode = AppMode.PLAYING

    def _open_quit_confirm(self) -> None:
        self._previous_mode = self.mode
        self.quit_confirm = QuitConfirmState()
        self.mode = AppMode.QUIT_CONFIRM

    def _cycle_filter(self, step: int) -> None:
        current = _FILTER_CYCLE.index(self.highscore_filter)
        self.highscore_filter = _FILTER_CYCLE[(current + step) % len(_FILTER_CYCLE)]

    # ------------------------------------------------------------------ modes

    def _handle_boot(self, command: Command) -> None:
        if command is Command.QUIT_REQUEST:
            self._open_quit_confirm()
        elif command in (Command.CONFIRM, Command.HARD_DROP):
            self._open_difficulty_select()
        elif command is Command.MOVE_LEFT:
            self._cycle_filter(-1)
        elif command is Command.MOVE_RIGHT:
            self._cycle_filter(1)

    def _handle_difficulty_select(self, command: Command) -> None:
        if command is Command.QUIT_REQUEST:
            self._open_quit_confirm()
        elif command is Command.MOVE_LEFT:
            self.difficulty_select.prev()
        elif command is Command.MOVE_RIGHT:
            self.difficulty_select.next()
        elif command is Command.CONFIRM:
            self._start_new_game(self.difficulty_select.selected)
        elif command is Command.CANCEL:
            self.mode = AppMode.BOOT_HIGHSCORES

    def _handle_playing(self, command: Command) -> None:
        if command is Command.QUIT_REQUEST:
            self._open_quit_confirm()
            return
        if command is Command.PAUSE:
            self.game.handle(command)
            if self.game.paused:
                self.mode = AppMode.PAUSED
            return
        # Enter (CONFIRM) doubles as the swap-with-next shortcut during play.
        if command is Command.CONFIRM:
            self.game.handle(Command.SWAP_NEXT)
            return
        self.game.handle(command)
        if self.game.state.game_over:
            self._enter_post_game()

    def _handle_paused(self, command: Command) -> None:
        if command is Command.QUIT_REQUEST:
            self._open_quit_confirm()
            return
        if command is Command.PAUSE:
            self.game.handle(command)
            if not self.game.paused:
                self.mode = AppMode.PLAYING

    def _handle_quit_confirm(self, command: Command) -> None:
        if command in (Command.MOVE_LEFT, Command.MOVE_RIGHT):
            self.quit_confirm.toggle()
        elif command is Command.CANCEL:
            self.mode = self._previous_mode
        elif command is Command.CONFIRM:
            if self.quit_confirm.yes_selected:
                self.mode = AppMode.EXITING
            else:
                self.mode = self._previous_mode
        elif command is Command.QUIT_REQUEST:
            # Pressing quit again confirms exit outright.
            self.mode = AppMode.EXITING

    def _handle_name_entry(self, command: Command) -> None:
        if command is Command.MOVE_LEFT:
            self.name_entry.cursor_prev()
        elif command is Command.MOVE_RIGHT:
            self.name_entry.cursor_next()
        elif command is Command.SOFT_DROP:
            self.name_entry.letter_down()
        elif command is Command.ROTATE_CW:
            # Up key in name-entry mode scrolls the alphabet forward.
            self.name_entry.letter_up()
        elif command is Command.CONFIRM or command is Command.CANCEL:
            self.name_entry.commit()
        elif command is Command.QUIT_REQUEST:
            self._open_quit_confirm()
            return

        if self.name_entry.committed:
            saved = self.game.record_score_if_eligible(self.name_entry.name())
            if not saved:
                # Score may have stopped qualifying (e.g. external change); ignore.
                self.game.score_recorded = True
            self._refresh_highscores()
            self.mode = AppMode.BOOT_HIGHSCORES
