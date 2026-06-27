# Petris

A Python Tetris clone with clean layered architecture, file-based persistence, and strict quality gates.

## Status
- v1.2 difficulty + speedup features complete.
- v1.3 natural-landing soft-lock window complete.
- v1.4 fixed name-entry controls, combo scoring multiplier with glowing HUD readout.
- v1.5 next-piece preview in the HUD and Up-key swap with the upcoming piece.
- 159 tests passing; 96.67% coverage (gate enforced at 96%).
- Ruff, Black, Mypy all clean.

## Features (v1.5)
- Single-player Tetris with the seven standard tetrominoes.
- 7-bag randomization (deterministic with seeded RNG).
- Hold piece, ghost piece, next-piece preview in the HUD, and swap-with-next on Up (blocked when the upcoming piece would collide at the current location).
- **Scoring** — see the [Scoring](#scoring) section below for the full breakdown of base line clear values, soft/hard-drop bonuses, difficulty multiplier, and the combo system.
- Local JSON persistence for configuration and highscores (no database).
- Atomic file writes and safe recovery from missing or malformed JSON files.
- Held-down soft drop — holding Down repeats at ~22 Hz for fast descent.
- Hard-drop slide window — Space drops to the ghost row and gives a short (~180 ms) window to nudge left/right or rotate before locking. Pressing Down inside the window locks immediately; sliding off the support cancels the lock.
- **Natural-landing soft-lock window** — when a piece touches down by gravity you also get a short (~500 ms) classic-Tetris lock-delay window to slide or rotate it one more time. Press Down to lock immediately. Sliding the piece off its support cancels the pending lock and lets it keep falling.
- Quit confirmation — press Q from any screen to open a Yes/No dialog. Pressing Q a second time inside the dialog force-exits.
- Boot/death high-score screen with arcade-style 3-letter name entry for qualifying scores.
- **Difficulty selector** — choose **Easy**, **Normal**, **Hard**, or **Insane** before starting a game. Harder difficulties drop pieces faster and award proportionally bigger scores.
- **Progressive speedup** — every 30 seconds of play, gravity gets a little faster (multiplied by 0.9), stacking on top of level + difficulty speed.
- **High-score level + difficulty** — entries record the level reached and the difficulty played. The boot high-score screen has a filter (All / Easy / Normal / Hard / Insane) so you can see the overall champions and the champions per difficulty.
- **Combo scoring multiplier** — every consecutive lock that clears at least one line grows a `combo` counter (it jumps by the number of lines cleared, so a triple clear bumps the combo straight to 3). Each clearing lock awards a combo bonus on top of the base line-clear points. A lock that clears no lines resets the combo to 0. The HUD shows `Combo: xN` followed by a row of sparkles whose length grows with the combo, and when the combo is active the line is drawn with a pulsing yellow halo that gets brighter and wider as the combo climbs.

## Out of Scope for v1 (YAGNI)
- Multiplayer / networking.
- Accounts / cloud sync.
- Replay system.

The architecture (interfaces in `petris.app.contracts`, composition root in `petris.main`) is structured so multiplayer can be added later by introducing a new session/event boundary and a network adapter without touching the domain layer.

## Architecture
Layered with a strict inward dependency rule:

```
presentation/composition (main.py)
        |
        v
  infrastructure (infra/*)  ---- implements ----> application contracts
        |                                              ^
        v                                              |
   application (app/*) ---------- depends on ----------+
        |
        v
      domain (domain/*)   <- pure Python, no Pygame, no I/O
```

Key rule: `petris.domain` and `petris.app` never import from `petris.infra` or `pygame`.

## Project Layout
```
src/petris/
  domain/        # pure rules, models, scoring
  app/           # commands, game service, contracts, highscores, config schema
  infra/         # JSON storage, paths, Pygame adapters
  main.py        # composition root
tests/
  unit/          # unit tests
  integration/   # storage + game flow integration tests
specs/           # implementation plan, progress tracker, notes
```

## Requirements
- Python 3.10+ (developed and tested against 3.10).
- SDL libraries available on the system for Pygame.

## Setup
```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

## Quick setup & checks

Create the virtualenv, install dev dependencies, run linters and tests with a single command:

```bash
make check
```

Or run the script directly:

```bash
./scripts/run_checks.sh
```

## Run the Game
```bash
. .venv/bin/activate
petris
```
Or:
```bash
python -m petris.main
```

## Default Controls
| Action                    | Key            |
|---------------------------|----------------|
| Move left                 | Left           |
| Move right                | Right          |
| Soft drop / hold to fall  | Down           |
| Hard drop (with slide)    | Space          |
| Rotate CW                 | Up             |
| Rotate CCW                | Z              |
| Hold piece                | C              |
| Swap with next piece      | Enter          |
| Pause / Resume            | P              |
| Restart                   | R              |
| Quit (opens confirmation) | Q              |
| Confirm / Start game      | Enter          |
| Cancel / Back             | Escape         |

In the name-entry screen, **Up** cycles the current letter forward (A→B→…), **Down** cycles it backward, **Left/Right** move between the three slots (clamped — no auto-commit), and **Enter** submits the name. Escape skips saving and returns to the boot screen.

## Scoring

Every point earned in Petris flows through the following pipeline:

1. **Base value.** Line clears use the classic Tetris table, multiplied by `level + 1`:
   - 1 line — 100 × (level + 1)
   - 2 lines — 300 × (level + 1)
   - 3 lines — 500 × (level + 1)
   - 4 lines (Tetris) — 800 × (level + 1)

   Soft drop awards 1 point per row dropped while Down is held; hard drop awards 2 points per row dropped on Space.

2. **Combo bonus.** Every lock that clears ≥ 1 line extends a `combo` counter by the number of lines cleared (so clearing 3 at once jumps it straight to 3, and clearing 1×3 across three drops also ends at 3). On every such lock the combo bonus is:

   `combo_bonus = 50 × combo × (level + 1)`

   The combo bonus is added on top of the base line value. A lock that clears no lines resets the combo to 0.

3. **Difficulty multiplier.** All earned points (base line clear, combo bonus, soft drop, hard drop) are scaled by the chosen difficulty’s `score_multiplier`:

   | Difficulty | Gravity factor | Score multiplier |
   |------------|----------------|------------------|
   | Easy       | 1.5× slower     | 0.5×              |
   | Normal     | 1.0×            | 1.0×              |
   | Hard       | 0.6× faster     | 2.0×              |
   | Insane     | 0.35× faster    | 4.0×              |

For example, on Normal at level 0 a triple clear that extends a combo from 2 to 5 awards `500 + 50×5×1 = 750` points. On Hard the same clear awards `750 × 2 = 1500` points.

The HUD shows the live combo as `Combo: xN` with a sparkle trail; the line pulses brighter and wider for larger combos.

## Screens
- **Boot high-score screen** — shown when the game launches. Lists the top scores with their level and difficulty. Left/Right cycles the filter (All / Easy / Normal / Hard / Insane). Enter opens the difficulty selector; Q opens the quit dialog.
- **Difficulty selector** — Left/Right to pick Easy/Normal/Hard/Insane, Enter to begin, Esc to go back to the high-score screen.
- **Gameplay** — standard Tetris HUD with score, level, lines, difficulty, current speedup tier, elapsed time, hold, and in-game controls hints.
- **Quit dialog** — modal Yes/No confirmation reachable from any screen via Q.
- **Name entry** — arcade-style three-letter input shown after a game-over that qualifies for the high-score list. Saves the player's name, score, level reached, and difficulty. Non-qualifying scores return straight to the boot high-score screen.

Controls are stored in `config.json` and can be customized there.

## Quality Gates
Run locally:
```bash
ruff check .
black --check .
mypy
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy pytest
```

Coverage policy:
- Global threshold: `--cov-fail-under=96` (configured in `pyproject.toml`).
- Pygame adapter modules and the composition root are excluded from coverage.

## Persistence
Data is stored as JSON in the platform user data directory:
- Linux: `$XDG_DATA_HOME/petris/` (or `~/.local/share/petris/` if unset).

Files:
- `config.json` — versioned configuration document; missing or invalid fields are filled from defaults.
- `highscores.json` — list of `{name, score}` entries, normalized to top 10 in descending order.

Both files use atomic writes (temp file + `os.replace`) and recover from malformed JSON by falling back to defaults.

## CI
GitHub Actions runs lint, format check, type check, and tests with coverage on push and pull requests to `main` (see `.github/workflows/ci.yml`).

## Specs and Progress
- `specs/implementation-plan.md` — full plan.
- `specs/progress.md` — milestone tracker, kept in sync with implementation.
- `specs/supporting-notes.md` — design notes.
