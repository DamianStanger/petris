# Petris Progress Tracker

This file is the canonical progress log for implementation work.

## Current Status
- Overall: **v1 implementation complete and verified locally**
- Last updated: 2026-05-29

## Milestones
1. Baseline and tooling — **Done**
   - pyproject.toml with pytest, pytest-cov, ruff, black, mypy configured.
   - src layout with `petris` package.
   - Coverage gate set at `--cov-fail-under=96`.
   - Pre-commit config and GitHub Actions CI workflow added.

2. Domain core — **Done**
   - Tetromino definitions and rotations.
   - 7-bag randomizer with injectable RNG.
   - Board with bounds/collision/lock/clear.
   - Scoring + gravity progression.
   - Pure rule functions: spawn, move, rotate, soft/hard drop, hold, ghost, gravity.

3. Application orchestration — **Done**
   - `GameService` orchestrates commands, ticks, pause/restart, score persistence.
   - `Command` enum.
   - `HighscoreStorage` / `ConfigStorage` / `Clock` protocols.
   - Highscore normalization/insertion/qualification logic.
   - Config schema with defaults merge and validation.

4. Infrastructure adapters — **Done**
   - JSON config + highscore storage with atomic writes and malformed-file recovery.
   - Platform-aware user data path resolution (XDG-respecting).
   - Pygame renderer/input/clock adapters (composition root only, excluded from coverage).

5. Test completion and hardening — **Done**
   - 98 tests passing (unit + integration).
   - Coverage 98.56% (gate = 96%).
   - Strict mypy passes on domain/app/storage/paths.
   - Ruff and black both clean.

6. Documentation and release readiness — **Done for v1**
   - README updated with architecture, controls, run/test commands.
   - Specs (plan, progress, supporting notes) maintained under `specs/`.

## Quality Gate Targets
- Ruff lint: **Passing**
- Black format check: **Passing**
- Mypy type check (strict): **Passing**
- Pytest unit + integration: **98/98 passing**
- Coverage: **98.56% (>= 96% required)**

## Progress Log
- 2026-05-29: Added implementation plan, progress tracker, supporting docs, and initial README.
- 2026-05-29: Implemented domain layer, application layer, infrastructure adapters, composition root.
- 2026-05-29: Added full unit and integration test suite. Verified ruff, black, mypy, and pytest+coverage all pass locally inside `.venv`.

## Risks and Watchlist
- Pygame adapters are not unit-tested (omitted from coverage); manual smoke test recommended before any UI changes.
- Simple rotation (no SRS wall kicks) by design — revisit if play-feel feedback warrants it.
- Future multiplayer work will require introducing a session/event layer; current contracts are designed to allow it without touching domain logic.

## Next Actions
1. Initial manual playtest run on a desktop.
2. Optional: add audio assets and wire through a thin Pygame audio adapter.
3. When multiplayer is scheduled: introduce a `Session`/`Event` boundary and a network adapter — domain code should remain untouched.
