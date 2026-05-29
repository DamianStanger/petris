"""Application service orchestrating a single-player Petris session."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from petris.app.commands import Command
from petris.app.contracts import HighscoreStorage
from petris.app.highscores import insert as insert_highscore
from petris.app.highscores import qualifies
from petris.domain.bag import SevenBag
from petris.domain.rules import (
    GameState,
    apply_gravity,
    hard_drop,
    hold_piece,
    soft_drop,
    spawn_piece,
    try_move,
    try_rotate,
)


@dataclass
class GameService:
    """Coordinates a single-player game: commands, time, and highscore persistence."""

    highscores: HighscoreStorage
    rng: random.Random = field(default_factory=random.Random)
    state: GameState = field(default_factory=GameState)
    bag: SevenBag = field(init=False)
    paused: bool = False
    score_recorded: bool = False

    def __post_init__(self) -> None:
        self.bag = SevenBag(self.rng)

    def start_new_game(self) -> None:
        """Reset state and spawn the first piece."""
        self.state = GameState()
        self.bag = SevenBag(self.rng)
        self.paused = False
        self.score_recorded = False
        spawn_piece(self.state, self.bag.next_piece())

    def handle(self, command: Command) -> None:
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
            try_move(self.state, 0, -1)
        elif command is Command.MOVE_RIGHT:
            try_move(self.state, 0, 1)
        elif command is Command.ROTATE_CW:
            try_rotate(self.state, 1)
        elif command is Command.ROTATE_CCW:
            try_rotate(self.state, -1)
        elif command is Command.SOFT_DROP:
            soft_drop(self.state)
        elif command is Command.HARD_DROP:
            hard_drop(self.state, self.bag)
        elif command is Command.HOLD:
            hold_piece(self.state, self.bag)

    def tick(self, dt_seconds: float) -> None:
        """Advance the game by ``dt_seconds``."""
        if self.paused or self.state.game_over:
            return
        apply_gravity(self.state, dt_seconds, self.bag)

    def record_score_if_eligible(self, player_name: str) -> bool:
        """If the game is over and the score qualifies, persist it. Returns True if saved."""
        if not self.state.game_over or self.score_recorded:
            return False
        entries = self.highscores.load()
        if not qualifies(entries, self.state.score.score):
            self.score_recorded = True
            return False
        updated = insert_highscore(entries, player_name, self.state.score.score)
        self.highscores.save(list(updated))
        self.score_recorded = True
        return True
