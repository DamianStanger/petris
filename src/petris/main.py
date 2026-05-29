"""Composition root: wires adapters to the application and runs the game loop."""

from __future__ import annotations

import sys

import pygame

from petris.app.commands import Command
from petris.app.game_service import GameService
from petris.infra.file_storage import JsonConfigStorage, JsonHighscoreStorage
from petris.infra.paths import user_data_dir
from petris.infra.pygame_clock import PygameClock
from petris.infra.pygame_input import poll_commands
from petris.infra.pygame_renderer import WINDOW_HEIGHT, WINDOW_WIDTH, PygameRenderer


def main() -> int:
    """Run Petris until the player quits."""
    pygame.init()
    surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Petris")

    data_dir = user_data_dir()
    config_store = JsonConfigStorage(data_dir)
    highscore_store = JsonHighscoreStorage(data_dir)
    config = config_store.load()
    player_name = str(config.get("player_name", "Player"))

    service = GameService(highscores=highscore_store)
    service.start_new_game()

    renderer = PygameRenderer(surface)
    clock = PygameClock()

    running = True
    while running:
        dt = clock.tick()
        for command in poll_commands():
            if command is Command.PAUSE and not pygame.event.peek(pygame.QUIT):
                service.handle(command)
            else:
                service.handle(command)
        service.tick(dt)
        if service.state.game_over:
            service.record_score_if_eligible(player_name)
        renderer.draw(service.state, service.paused)
        if not pygame.display.get_init():
            running = False

    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
