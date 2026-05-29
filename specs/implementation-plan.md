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

## v1.1 — Arcade Polish (delivered)

Goals: bring the play-feel and shell experience closer to a classic arcade Tetris, while preserving the layered architecture and quality gates.

### Features
1. Held-down soft drop.
   - Holding the Down key continuously emits `SOFT_DROP` commands so the active piece falls quickly.
   - Implemented in the `PygameInput` adapter via a custom auto-repeat (`REPEAT_INITIAL_MS = 150`, `REPEAT_INTERVAL_MS = 45`, repeated for Left/Right/Down). Domain rules remain unchanged.

2. Hard-drop slide window.
   - `HARD_DROP` (Space) repositions the piece at the ghost row but does NOT lock immediately.
   - `GameService` tracks `lock_pending` and `lock_delay_remaining` (`HARD_DROP_LOCK_DELAY_SECONDS = 0.18`).
   - During the window, Left/Right/Rotate are still accepted and re-evaluate whether the piece is resting; sliding it off the support cancels the pending lock. Pressing Down inside the window locks immediately. Hold is disabled while pending.
   - New pure helper `petris.domain.rules.piece_is_resting(state)` underpins the check.

3. Q-to-quit with confirmation.
   - New command enum values: `QUIT_REQUEST`, `CONFIRM`, `CANCEL`.
   - New `AppController` state machine with `AppMode` (`BOOT_HIGHSCORES`, `PLAYING`, `PAUSED`, `QUIT_CONFIRM`, `NAME_ENTRY`, `EXITING`).
   - Q from any screen opens a modal Yes/No dialog. Left/Right toggles selection. Enter confirms. Esc cancels back to the previous mode. A second Q force-exits.

4. Boot/death high-score screen with three-letter name entry.
   - The app launches into `BOOT_HIGHSCORES` (loaded via the existing `HighscoreStorage`).
   - On game-over, qualifying scores enter `NAME_ENTRY` (arcade-style three slot A-Z cycler in `petris.app.name_entry.NameEntryState`). Non-qualifying scores return straight to the boot high-score screen.
   - On commit, `GameService.record_score_if_eligible(name)` persists the entry (idempotent via `score_recorded`).

### Architecture impact
- Domain: only minimal additions (`piece_is_resting`, `hard_drop` refactor to no longer auto-lock, new constant).
- App: `AppController`, `NameEntryState`, new commands; `GameService` extended with lock-delay fields and a `score_qualifies()` helper.
- Infra: `PygameInput` gains custom held-key repeat; `PygameRenderer` gains mode dispatch and three new screen renderers (highscores, quit dialog, name entry).
- Composition root (`main.py`) drives `AppController` and exits on `controller.should_exit`.

### Quality gate snapshot (post-v1.1)
- 129 tests passing (unit + integration).
- Coverage 96.43% (>= 96% gate).
- Ruff, Black, Mypy all clean.
