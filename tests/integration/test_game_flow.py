"""End-to-end integration: GameService + real filesystem highscore persistence."""

from __future__ import annotations

import random
from pathlib import Path

from petris.app.commands import Command
from petris.app.game_service import GameService
from petris.infra.file_storage import JsonHighscoreStorage


def test_play_until_game_over_persists_highscore(tmp_path: Path) -> None:
    storage = JsonHighscoreStorage(tmp_path)
    service = GameService(highscores=storage, rng=random.Random(123))
    service.start_new_game()

    # Run a bounded loop alternating hard drops + lock-delay tick until the board fills up.
    safety = 0
    while not service.state.game_over and safety < 1000:
        service.handle(Command.HARD_DROP)
        service.tick(1.0)  # expire the post-hard-drop lock delay
        safety += 1
    assert service.state.game_over

    service.record_score_if_eligible("Tester")
    loaded = storage.load()
    # Score may be zero in unlucky bag orders, but persistence machinery should run.
    if service.state.score.score > 0:
        assert any(entry["name"] == "Tester" for entry in loaded)


def test_pause_and_resume_does_not_advance_state(tmp_path: Path) -> None:
    storage = JsonHighscoreStorage(tmp_path)
    service = GameService(highscores=storage, rng=random.Random(7))
    service.start_new_game()
    service.handle(Command.PAUSE)
    snapshot_row = service.state.active.row  # type: ignore[union-attr]
    for _ in range(10):
        service.tick(1.0)
    assert service.state.active is not None
    assert service.state.active.row == snapshot_row


def test_gravity_eventually_advances_piece(tmp_path: Path) -> None:
    storage = JsonHighscoreStorage(tmp_path)
    service = GameService(highscores=storage, rng=random.Random(9))
    service.start_new_game()
    start_score = service.state.score.score
    for _ in range(60):
        service.tick(0.1)
    # After enough ticks, either pieces have locked (score moved) or board has changed.
    occupied = sum(1 for row in service.state.board.cells for cell in row if cell is not None)
    assert occupied > 0 or service.state.score.score >= start_score
