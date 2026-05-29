# Petris

A Python Tetris clone focused on clean architecture, strong quality gates, and reliable local persistence.

Status:
- Early planning and documentation phase.
- Implementation not started yet.

## Vision
Petris aims to deliver a polished single-player Tetris experience in v1 with:
- Smooth gameplay and clear controls.
- Local config and highscore persistence.
- High confidence code quality through testing, linting, formatting, and typing.

## v1 Scope
Included:
- Single-player gameplay loop.
- Hold piece, next queue, ghost piece.
- Scoring, level progression, and game-over flow.
- Configurable controls/settings saved to disk.
- Highscores saved to disk.

Excluded from v1:
- Multiplayer.
- Networking/cloud sync.
- Accounts and server-side persistence.

## Technology
- Python 3.11+
- Pygame for rendering/input/audio
- Pytest + pytest-cov for testing and coverage
- Ruff for linting
- Black for formatting
- Mypy for static typing

## Architecture Overview
Planned layered design:
- Domain: pure gameplay rules and state transitions.
- Application: orchestration/use-cases and state flow.
- Infrastructure: framework and persistence adapters.
- Composition root: application startup wiring.

Design principle:
- Keep domain logic free from Pygame and filesystem dependencies.

## Testing and Quality
The project is intended to enforce the following in CI:
- Unit tests and integration tests both required.
- Coverage gate above 95% (configured at 96%).
- Lint, format check, and type check all required.

## Persistence
No database is used.

Planned persistence files:
- Config: versioned JSON.
- Highscores: versioned JSON.

Persistence behavior:
- Validate and merge defaults on load.
- Recover safely from malformed files.
- Use atomic writes to reduce corruption risk.

## Repository Layout (planned)
- `src/petris/` application code
- `tests/unit/` unit tests
- `tests/integration/` integration tests
- `specs/` planning and progress docs

## Specs and Tracking
See:
- `specs/implementation-plan.md`
- `specs/progress.md`
- `specs/supporting-notes.md`

These files are intended to be kept current as implementation progresses.

## Next Planned Steps
1. Scaffold project files and tool configuration.
2. Add CI and pre-commit checks.
3. Implement domain logic with unit tests first.
