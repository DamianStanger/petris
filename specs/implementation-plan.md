# Petris v1 Implementation Plan

## Scope
Deliver a polished single-player Tetris clone in Python using Pygame.

Constraints:
- No database.
- Config and highscores persisted as JSON files on disk.
- Full unit and integration test suites.
- Linting, formatting, and type-checking in CI.
- Global coverage target above 95% (enforced at 96%).
- Architecture supports future multiplayer evolution without implementing multiplayer in v1 (YAGNI).

## Engineering Principles
- Separation of concerns via explicit layers.
- Domain-first implementation (pure logic before framework adapters).
- Deterministic behavior for tests (injectable RNG and time).
- Keep APIs small and purpose-driven.
- Avoid speculative abstractions unless they reduce near-term coupling.

## Architecture
### Layering
1. Domain layer:
- Pure game rules and state transitions.
- No imports from Pygame or filesystem modules.

2. Application layer:
- Use-cases and orchestration (start, tick, pause, resume, restart, game over).
- Depends on domain and contracts only.

3. Infrastructure layer:
- Pygame renderer/input adapters.
- Filesystem persistence adapters.

4. Composition root:
- Wires concrete adapters to application services.

### Dependency Rule
Outer layers can depend on inner layers. Inner layers must not depend on outer layers.

## Planned Project Structure
- `pyproject.toml`
- `README.md`
- `src/petris/main.py`
- `src/petris/domain/`
- `src/petris/app/`
- `src/petris/infra/`
- `tests/unit/`
- `tests/integration/`
- `.pre-commit-config.yaml`
- `.github/workflows/ci.yml`

## Phases
1. Baseline and tooling
- Establish package layout and dependency/tool configuration.
- Configure ruff, black, mypy, pytest, pytest-cov.
- Add CI quality gates and pre-commit hooks.

2. Domain core
- Implement board, piece, bag, scoring, and state models.
- Implement collision, movement, rotation, lock, clear, and game-over rules.

3. Application orchestration
- Implement lifecycle use-cases and command handling.
- Add v1 features: hold, next queue, ghost piece, score/level tracking.

4. Infrastructure adapters
- Implement Pygame rendering/input adapters.
- Implement file-based config/highscore persistence with schema versioning.
- Add safe recovery and atomic writes.

5. Test completion and hardening
- Achieve coverage gate above 95% globally.
- Expand integration scenarios for gameplay loop and persistence.
- Verify architecture boundaries with import discipline.

6. Documentation and release readiness
- Document architecture, commands, controls, and persistence behavior.
- Capture explicit v1 exclusions and multiplayer evolution path.

## Testing Strategy
### Unit Tests
Focus on domain and application logic:
- Rotation and collision edge cases.
- Locking and line-clear behavior.
- Score and level progression.
- Bag generation invariants.
- Config and highscore schema/recovery paths.

### Integration Tests
Validate module interaction:
- App + adapters in headless mode.
- End-to-end game flow (new game to game over).
- Real filesystem persistence with temporary directories.

### Coverage Policy
- Global threshold: `--cov-fail-under=96`.
- Critical modules target near 100%.

## YAGNI Guardrails
Included in v1:
- Single-player only.
- Local persistence only.

Explicitly out of scope for v1:
- Networking and multiplayer runtime.
- Matchmaking and synchronization logic.
- Accounts and cloud storage.

Future-ready seams (minimal, not speculative):
- Input provider contract.
- Session/player abstraction with single-player implementation.
- Event contract suitable for future network adapter.

## Definition of Done for v1
- Feature-complete single-player gameplay with polish.
- Stable file-based persistence for config and highscores.
- Full quality gates passing in CI.
- Coverage above 95% enforced by gate.
- Documentation sufficient for setup, run, test, and contribution.
