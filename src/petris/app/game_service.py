"""Application service orchestrating a single-player Petris session."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from petris.app.commands import Command
from petris.app.contracts import HighscoreStorage
from petris.app.highscores import insert as insert_highscore
from petris.app.highscores import qualifies
from petris.domain.bag import SevenBag
from petris.domain.constants import HARD_DROP_LOCK_DELAY_SECONDS, SOFT_LOCK_DELAY_SECONDS
from petris.domain.difficulty import Difficulty, score_multiplier
from petris.domain.rules import (
    GameState,
    apply_gravity,
    hard_drop,
    hold_piece,
    lock_and_advance,
    piece_is_resting,
    soft_drop,
    spawn_piece,
    swap_with_next,
    try_move,
    try_rotate,
)


@dataclass
class GameService:
    """Coordinates a single-player game: commands, time, lock-delay, and persistence."""

    highscores: HighscoreStorage
    rng: random.Random = field(default_factory=random.Random)
    state: GameState = field(default_factory=GameState)
    bag: SevenBag = field(init=False)
    paused: bool = False
    score_recorded: bool = False
    lock_pending: bool = False
    lock_delay_remaining: float = 0.0
    _active_lock_window: float = 0.0

    def __post_init__(self) -> None:
        self.bag = SevenBag(self.rng)

    def start_new_game(self, difficulty: Difficulty = Difficulty.NORMAL) -> None:
        """Reset state and spawn the first piece at the chosen difficulty."""
        self.state = GameState(difficulty=difficulty)
        self.state.score.score_multiplier = score_multiplier(difficulty)
        self.bag = SevenBag(self.rng)
        self.paused = False
        self.score_recorded = False
        self.lock_pending = False
        self.lock_delay_remaining = 0.0
        self._active_lock_window = 0.0
        # Prime the next-piece queue and spawn the first piece from it so the
        # HUD preview is accurate from frame 1.
        self.state.next = self.bag.next_piece()
        upcoming = self.state.next
        self.state.next = self.bag.next_piece()
        spawn_piece(self.state, upcoming)

    def handle(self, command: Command) -> None:  # noqa: PLR0912
        """Process a player command."""
        if command is Command.RESTART:
            self.start_new_game()
            return
        if command is Command.PAUSE:
            self.paused = not self.paused
            return
        if self.paused or self.state.game_over or self.state.active is None:
            return
        if command is Command.MOVE_LEFT:
            if try_move(self.state, 0, -1):
                self._refresh_lock_pending()
        elif command is Command.MOVE_RIGHT:
            if try_move(self.state, 0, 1):
                self._refresh_lock_pending()
        elif command is Command.ROTATE_CW:
            if try_rotate(self.state, 1):
                self._refresh_lock_pending()
        elif command is Command.ROTATE_CCW:
            if try_rotate(self.state, -1):
                self._refresh_lock_pending()
        elif command is Command.SOFT_DROP:
            if self.lock_pending:
                self._lock_now()
            else:
                soft_drop(self.state)
        elif command is Command.HARD_DROP:
            self._begin_hard_drop()
        elif command is Command.HOLD and not self.lock_pending:
            hold_piece(self.state, self.bag)
        elif command is Command.SWAP_NEXT and not self.lock_pending and swap_with_next(self.state):
            self._refresh_lock_pending()

    def _begin_hard_drop(self) -> None:
        hard_drop(self.state)
        self._start_lock_window(HARD_DROP_LOCK_DELAY_SECONDS)
        self.state.time_since_gravity = 0.0

    def _start_lock_window(self, seconds: float) -> None:
        self.lock_pending = True
        self.lock_delay_remaining = seconds
        self._active_lock_window = seconds

    def _refresh_lock_pending(self) -> None:
        """If the player slid the piece off its support, cancel the pending lock."""
        if not self.lock_pending:
            return
        if not piece_is_resting(self.state):
            self.lock_pending = False
            self.lock_delay_remaining = 0.0
            self._active_lock_window = 0.0
        else:
            # Successful nudge while still resting: refresh the same-length window.
            self.lock_delay_remaining = self._active_lock_window

    def _lock_now(self) -> None:
        self.lock_pending = False
        self.lock_delay_remaining = 0.0
        self._active_lock_window = 0.0
        lock_and_advance(self.state, self.bag)

    def tick(self, dt_seconds: float) -> None:
        """Advance the game by ``dt_seconds``."""
        if self.paused or self.state.game_over:
            return
        if self.lock_pending:
            self.lock_delay_remaining -= dt_seconds
            if self.lock_delay_remaining <= 0:
                self._lock_now()
            return
        # If the piece is already resting on its support, open a soft-lock
        # window instead of letting gravity push it further (it can't anyway).
        if self.state.active is not None and piece_is_resting(self.state):
            self._start_lock_window(SOFT_LOCK_DELAY_SECONDS)
            return
        apply_gravity(self.state, dt_seconds, self.bag)
        # If gravity moved the piece into a resting position this tick, open the
        # soft-lock window so the player still gets a moment to nudge it.
        if self.state.active is not None and piece_is_resting(self.state):
            self._start_lock_window(SOFT_LOCK_DELAY_SECONDS)

    def record_score_if_eligible(self, player_name: str) -> bool:
        """If the game is over and the score qualifies, persist it. Returns True if saved."""
        if not self.state.game_over or self.score_recorded:
            return False
        entries = self.highscores.load()
        if not qualifies(entries, self.state.score.score):
            self.score_recorded = True
            return False
        updated = insert_highscore(
            entries,
            player_name,
            self.state.score.score,
            level=self.state.score.level,
            difficulty=self.state.difficulty,
        )
        self.highscores.save(list(updated))
        self.score_recorded = True
        return True

    def score_qualifies(self) -> bool:
        """Return True if the current score would enter the highscore list."""
        if not self.state.game_over or self.score_recorded:
            return False
        return qualifies(self.highscores.load(), self.state.score.score)
