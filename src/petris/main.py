"""Composition root: wires adapters to the application and runs the game loop."""

from __future__ import annotations

import sys

import pygame

from petris.app.app_controller import AppController
from petris.app.game_service import GameService
from petris.infra.file_storage import JsonConfigStorage, JsonHighscoreStorage
from petris.infra.paths import user_data_dir
from petris.infra.pygame_clock import PygameClock
from petris.infra.pygame_input import PygameInput
from petris.infra.pygame_renderer import WINDOW_HEIGHT, WINDOW_WIDTH, PygameRenderer


def main() -> int:
    """Run Petris until the player chooses to exit."""
    pygame.init()
    surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Petris")

    data_dir = user_data_dir()
    JsonConfigStorage(data_dir).load()  # ensures defaults are written on first launch
    highscore_store = JsonHighscoreStorage(data_dir)

    service = GameService(highscores=highscore_store)
    controller = AppController(game=service)
    renderer = PygameRenderer(surface)
    clock = PygameClock()
    input_source = PygameInput()

    while not controller.should_exit:
        dt = clock.tick()
        for command in input_source.poll(dt):
            controller.handle(command)
            if controller.should_exit:
                break
        controller.tick(dt)
        renderer.draw(controller)

    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
