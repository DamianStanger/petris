"""Game-wide constants for board geometry, gravity, and scoring."""

from __future__ import annotations

BOARD_WIDTH: int = 10
BOARD_HEIGHT: int = 20
SPAWN_COLUMN: int = 3
SPAWN_ROW: int = 0

MAX_LEVEL: int = 20

LINE_SCORES: dict[int, int] = {
    1: 100,
    2: 300,
    3: 500,
    4: 800,
}

SOFT_DROP_POINTS_PER_CELL: int = 1
HARD_DROP_POINTS_PER_CELL: int = 2
LINES_PER_LEVEL: int = 10

# Per-step bonus awarded when consecutive locks each clear at least one line.
# Classic Tetris combo formula: bonus = COMBO_BONUS_PER_STEP * combo * (level+1),
# where ``combo`` is the number of *consecutive* clearing locks BEFORE this one
# (so the first clear in a streak adds nothing; the second adds one step, etc.).
COMBO_BONUS_PER_STEP: int = 50

# Short window after a hard drop where the player can still nudge the piece
# left/right or rotate it before it locks. Encourages quick "slide" finesse.
# Matched to the natural-landing soft-lock window so the slide feel is
# consistent whether the piece arrived by hard drop or by gravity.
HARD_DROP_LOCK_DELAY_SECONDS: float = 0.5

# Longer, classic-Tetris-style window for natural gravity landings. When a piece
# touches down on its own, the player gets a brief moment to slide or rotate it
# into place before it locks.
SOFT_LOCK_DELAY_SECONDS: float = 0.5

# Every SPEEDUP_INTERVAL_SECONDS of elapsed play time, gravity is multiplied by
# SPEEDUP_FACTOR (i.e. pieces fall a little faster). This stacks on top of the
# level- and difficulty-derived base gravity.
SPEEDUP_INTERVAL_SECONDS: float = 30.0
SPEEDUP_FACTOR: float = 0.9

# Gravity in seconds per cell drop, per level. Indexed by level (clamped to MAX_LEVEL).
GRAVITY_SECONDS_PER_CELL: tuple[float, ...] = (
    1.000,  # 0
    0.793,
    0.617,
    0.473,
    0.355,
    0.262,
    0.190,
    0.135,
    0.094,
    0.064,
    0.043,
    0.028,
    0.018,
    0.011,
    0.007,
    0.005,
    0.004,
    0.003,
    0.002,
    0.001,
    0.001,  # 20
)
