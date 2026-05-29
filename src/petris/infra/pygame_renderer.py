"""Pygame-based renderer for Petris: gameplay, highscores, difficulty, dialogs, name entry."""

from __future__ import annotations

from collections.abc import Mapping

import pygame

from petris.app.app_controller import AppController, AppMode
from petris.domain.constants import BOARD_HEIGHT, BOARD_WIDTH, SPEEDUP_INTERVAL_SECONDS
from petris.domain.difficulty import Difficulty
from petris.domain.rules import GameState, ghost_row
from petris.domain.tetromino import PieceType, piece_cells

CELL_SIZE = 28
HUD_WIDTH = 240
WINDOW_WIDTH = BOARD_WIDTH * CELL_SIZE + HUD_WIDTH
WINDOW_HEIGHT = BOARD_HEIGHT * CELL_SIZE

COLORS: dict[PieceType, tuple[int, int, int]] = {
    PieceType.I: (0, 240, 240),
    PieceType.O: (240, 240, 0),
    PieceType.T: (160, 0, 240),
    PieceType.S: (0, 240, 0),
    PieceType.Z: (240, 0, 0),
    PieceType.J: (0, 0, 240),
    PieceType.L: (240, 160, 0),
}
BG_COLOR = (15, 15, 25)
PANEL_COLOR = (25, 25, 40)
GRID_COLOR = (40, 40, 55)
GHOST_COLOR = (90, 90, 110)
TEXT_COLOR = (230, 230, 240)
ACCENT_COLOR = (255, 220, 80)
MUTED_COLOR = (150, 150, 165)


class PygameRenderer:
    """Draws the current app state to a Pygame display surface."""

    def __init__(self, surface: pygame.Surface) -> None:
        self._surface = surface
        self._font = pygame.font.SysFont("monospace", 18)
        self._big = pygame.font.SysFont("monospace", 32, bold=True)

    def draw(self, controller: AppController) -> None:
        self._surface.fill(BG_COLOR)
        if controller.mode in (AppMode.PLAYING, AppMode.PAUSED):
            self._draw_game(controller.game.state, controller.mode is AppMode.PAUSED)
        if controller.mode is AppMode.BOOT_HIGHSCORES:
            self._draw_highscores(controller.highscores_snapshot, controller.highscore_filter)
        if controller.mode is AppMode.DIFFICULTY_SELECT:
            self._draw_difficulty_select(
                controller.difficulty_select.options,
                controller.difficulty_select.cursor,
            )
        if controller.mode is AppMode.QUIT_CONFIRM:
            self._draw_quit_confirm(controller.quit_confirm.yes_selected)
        if controller.mode is AppMode.NAME_ENTRY:
            self._draw_name_entry(
                controller.name_entry.letters,
                controller.name_entry.cursor,
                controller.game.state.score.score,
            )
        pygame.display.flip()

    def _draw_game(self, state: GameState, paused: bool) -> None:
        self._draw_board(state)
        self._draw_ghost(state)
        self._draw_active(state)
        self._draw_hud(state, paused)

    def _draw_board(self, state: GameState) -> None:
        for row in range(BOARD_HEIGHT):
            for col in range(BOARD_WIDTH):
                rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                cell = state.board.cells[row][col]
                if cell is None:
                    pygame.draw.rect(self._surface, GRID_COLOR, rect, 1)
                else:
                    pygame.draw.rect(self._surface, COLORS[cell], rect)

    def _draw_ghost(self, state: GameState) -> None:
        if state.active is None:
            return
        landing_row = ghost_row(state)
        if landing_row is None:
            return
        dr = landing_row - state.active.row
        for r, c in state.active.cells():
            rect = pygame.Rect(c * CELL_SIZE, (r + dr) * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self._surface, GHOST_COLOR, rect, 2)

    def _draw_active(self, state: GameState) -> None:
        if state.active is None:
            return
        color = COLORS[state.active.piece_type]
        for r, c in state.active.cells():
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self._surface, color, rect)

    def _draw_hud(self, state: GameState, paused: bool) -> None:
        x = BOARD_WIDTH * CELL_SIZE + 12
        # Draw the next-piece preview at the top of the HUD; HUD text starts below it.
        next_panel_height = self._draw_next_preview(state.next, x, 12)
        text_origin_y = 12 + next_panel_height + 8
        speed_tier = int(state.elapsed_seconds // SPEEDUP_INTERVAL_SECONDS)
        combo = max(state.score.combo, 0)
        sparkles = self._sparkles_for(combo)
        combo_line = f"Combo: x{combo} {sparkles}".rstrip()
        lines: list[tuple[str, bool]] = [
            (f"Score: {state.score.score}", False),
            (f"Level: {state.score.level}", False),
            (f"Lines: {state.score.lines_cleared}", False),
            (f"Diff:  {state.difficulty.value}", False),
            (f"Speed: +{speed_tier}", False),
            (f"Time:  {int(state.elapsed_seconds)}s", False),
            (f"Hold:  {state.hold.value if state.hold else '-'}", False),
            (combo_line, combo > 0),
            ("", False),
            ("Q: quit", False),
            ("P: pause", False),
        ]
        if paused:
            lines.append(("[PAUSED]", False))
        for index, (line, glow) in enumerate(lines):
            y = text_origin_y + index * 22
            if glow:
                self._draw_glow_text(line, x, y, combo)
            else:
                surface = self._font.render(line, True, TEXT_COLOR)
                self._surface.blit(surface, (x, y))

    def _draw_next_preview(self, next_type: PieceType | None, x: int, y: int) -> int:
        """Draw the upcoming-piece preview block and return the panel's pixel height."""
        label = self._font.render("NEXT", True, ACCENT_COLOR)
        self._surface.blit(label, (x, y))
        cell_px = 16
        grid_rows, grid_cols = 2, 4
        panel_top = y + label.get_height() + 4
        panel_rect = pygame.Rect(x, panel_top, grid_cols * cell_px + 8, grid_rows * cell_px + 8)
        pygame.draw.rect(self._surface, PANEL_COLOR, panel_rect)
        pygame.draw.rect(self._surface, GRID_COLOR, panel_rect, 1)
        if next_type is not None:
            offsets = piece_cells(next_type, 0)
            color = COLORS[next_type]
            for r, c in offsets:
                cell = pygame.Rect(
                    panel_rect.left + 4 + c * cell_px,
                    panel_rect.top + 4 + r * cell_px,
                    cell_px - 1,
                    cell_px - 1,
                )
                pygame.draw.rect(self._surface, color, cell)
        return label.get_height() + 4 + panel_rect.height

    @staticmethod
    def _sparkles_for(combo: int) -> str:
        """Return a sparkle string whose length grows with the combo value."""
        if combo <= 0:
            return ""
        # More sparkles for bigger combos, but cap so the HUD stays readable.
        return "*" * min(combo, 12)

    def _draw_glow_text(self, text: str, x: int, y: int, intensity: int) -> None:
        """Render ``text`` with a pulsing halo whose strength scales with ``intensity``."""
        # Pulse 0..7 from the wall clock so the glow shimmers each frame.
        pulse = (pygame.time.get_ticks() // 90) % 8
        base_alpha = min(255, 110 + intensity * 12 + pulse * 8)
        glow_radius = 1 + min(3, intensity // 2)
        glow_color = (255, 240, 140)
        halo = self._font.render(text, True, glow_color)
        for dx in range(-glow_radius, glow_radius + 1):
            for dy in range(-glow_radius, glow_radius + 1):
                if dx == 0 and dy == 0:
                    continue
                ghost = halo.copy()
                falloff = (abs(dx) + abs(dy)) or 1
                ghost.set_alpha(max(20, base_alpha // (falloff + 1)))
                self._surface.blit(ghost, (x + dx, y + dy))
        main = self._font.render(text, True, ACCENT_COLOR)
        self._surface.blit(main, (x, y))

    def _draw_highscores(
        self,
        entries: list[Mapping[str, object]],
        active_filter: Difficulty | None,
    ) -> None:
        title = self._big.render("PETRIS", True, ACCENT_COLOR)
        subtitle = self._font.render("HIGH SCORES", True, TEXT_COLOR)
        self._surface.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 30))
        self._surface.blit(subtitle, (WINDOW_WIDTH // 2 - subtitle.get_width() // 2, 78))
        filter_label = active_filter.value if active_filter else "all"
        filter_text = self._font.render(f"<  filter: {filter_label}  >", True, ACCENT_COLOR)
        self._surface.blit(filter_text, (WINDOW_WIDTH // 2 - filter_text.get_width() // 2, 104))
        header = self._font.render("  #  NAME    SCORE  LVL   DIFF", True, MUTED_COLOR)
        self._surface.blit(header, (WINDOW_WIDTH // 2 - 170, 138))
        if not entries:
            empty = self._font.render("(no scores yet)", True, TEXT_COLOR)
            self._surface.blit(empty, (WINDOW_WIDTH // 2 - empty.get_width() // 2, 170))
        else:
            for index, entry in enumerate(entries[:10]):
                level = entry.get("level", "-")
                difficulty = entry.get("difficulty", "-")
                row = self._font.render(
                    f"{index + 1:2}. {entry['name']!s:>3}  {int(entry['score']):>8}  "
                    f"{level!s:>3}  {difficulty!s:>6}",
                    True,
                    TEXT_COLOR,
                )
                self._surface.blit(row, (WINDOW_WIDTH // 2 - 170, 164 + index * 22))
        prompt = self._font.render("ENTER: play   LEFT/RIGHT: filter   Q: quit", True, ACCENT_COLOR)
        self._surface.blit(
            prompt, (WINDOW_WIDTH // 2 - prompt.get_width() // 2, WINDOW_HEIGHT - 36)
        )

    def _draw_difficulty_select(self, options: list[Difficulty], cursor: int) -> None:
        title = self._big.render("SELECT DIFFICULTY", True, ACCENT_COLOR)
        self._surface.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 100))
        spacing = 110
        total = spacing * (len(options) - 1)
        for index, option in enumerate(options):
            color = ACCENT_COLOR if index == cursor else TEXT_COLOR
            glyph = self._font.render(option.value.upper(), True, color)
            x = WINDOW_WIDTH // 2 - total // 2 - glyph.get_width() // 2 + index * spacing
            self._surface.blit(glyph, (x, 220))
            if index == cursor:
                underline = pygame.Rect(
                    x - 4, 220 + glyph.get_height() + 4, glyph.get_width() + 8, 3
                )
                pygame.draw.rect(self._surface, ACCENT_COLOR, underline)
        hint_lines = [
            "LEFT/RIGHT: choose   ENTER: start   ESC: back",
            "Harder difficulty = faster blocks and bigger scores",
            f"Pieces also speed up every {int(SPEEDUP_INTERVAL_SECONDS)} seconds of play",
        ]
        for index, line in enumerate(hint_lines):
            surface = self._font.render(line, True, TEXT_COLOR)
            self._surface.blit(
                surface,
                (WINDOW_WIDTH // 2 - surface.get_width() // 2, 340 + index * 24),
            )

    def _draw_quit_confirm(self, yes_selected: bool) -> None:
        panel = pygame.Rect(0, 0, 360, 160)
        panel.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        pygame.draw.rect(self._surface, PANEL_COLOR, panel)
        pygame.draw.rect(self._surface, ACCENT_COLOR, panel, 2)
        question = self._font.render("Quit Petris?", True, TEXT_COLOR)
        self._surface.blit(question, (panel.centerx - question.get_width() // 2, panel.top + 24))
        yes_color = ACCENT_COLOR if yes_selected else TEXT_COLOR
        no_color = ACCENT_COLOR if not yes_selected else TEXT_COLOR
        yes_label = self._font.render("[ Yes ]", True, yes_color)
        no_label = self._font.render("[ No ]", True, no_color)
        self._surface.blit(yes_label, (panel.centerx - 80, panel.bottom - 60))
        self._surface.blit(no_label, (panel.centerx + 20, panel.bottom - 60))
        hint = self._font.render("Left/Right to choose, Enter to confirm", True, TEXT_COLOR)
        self._surface.blit(hint, (panel.centerx - hint.get_width() // 2, panel.bottom - 28))

    def _draw_name_entry(self, letters: list[str], cursor: int, score: int) -> None:
        title = self._big.render("NEW HIGH SCORE!", True, ACCENT_COLOR)
        self._surface.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 80))
        score_label = self._font.render(f"Score: {score}", True, TEXT_COLOR)
        self._surface.blit(score_label, (WINDOW_WIDTH // 2 - score_label.get_width() // 2, 130))
        for index, letter in enumerate(letters):
            color = ACCENT_COLOR if index == cursor else TEXT_COLOR
            glyph = self._big.render(letter, True, color)
            x = WINDOW_WIDTH // 2 - 60 + index * 50
            self._surface.blit(glyph, (x, 200))
            if index == cursor:
                underline = pygame.Rect(x - 4, 200 + glyph.get_height() + 4, 36, 3)
                pygame.draw.rect(self._surface, ACCENT_COLOR, underline)
        hint_lines = [
            "Up: next letter   Down: previous letter",
            "Left/Right: move cursor   Enter: submit",
        ]
        for index, line in enumerate(hint_lines):
            surface = self._font.render(line, True, TEXT_COLOR)
            self._surface.blit(
                surface, (WINDOW_WIDTH // 2 - surface.get_width() // 2, 320 + index * 24)
            )
