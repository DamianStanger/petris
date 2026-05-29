# Petris

A Python Tetris clone with clean layered architecture, file-based persistence, and strict quality gates.

## Status
- v1 implementation complete.
- 98 tests passing; 98.56% coverage (gate enforced at 96%).
- Ruff, Black, Mypy all clean.

## Features (v1)
- Single-player Tetris with the seven standard tetrominoes.
- 7-bag randomization (deterministic with seeded RNG).
- Hold piece, ghost piece, next-piece spawn flow.
- Scoring with line clear, soft drop, hard drop, and level progression (up to level 20).
- Local JSON persistence for configuration and highscores (no database).
- Atomic file writes and safe recovery from missing or malformed JSON files.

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
| Action       | Key       |
|--------------|-----------|
| Move left    | Left      |
| Move right   | Right     |
| Soft drop    | Down      |
| Hard drop    | Space     |
| Rotate CW    | Up        |
| Rotate CCW   | Z         |
| Hold         | C         |
| Pause        | P         |
| Restart      | R         |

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
