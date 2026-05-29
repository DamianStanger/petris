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

## v1.2 — Difficulty and Progressive Speedup (delivered)

Goals: introduce arcade-style difficulty tiers and a global speedup so longer games keep getting harder, while letting players compare scores per difficulty.

### Features
1. Difficulty selector on boot.
   - `Difficulty` enum: `EASY`, `NORMAL`, `HARD`, `INSANE` (`src/petris/domain/difficulty.py`).
   - New `AppMode.DIFFICULTY_SELECT` + `DifficultySelectState`. Boot Enter/Space opens it, Left/Right cycle, Enter starts a game at the chosen difficulty, Esc returns to boot.

2. Per-difficulty gravity and scoring.
   - `gravity_factor(difficulty)` multiplies the base level-derived gravity interval (lower = faster pieces).
   - `score_multiplier(difficulty)` scales all earned points (line clears, soft drop, hard drop). Stored on `ScoreState.score_multiplier` and applied through a single `_scaled()` helper.

3. Progressive speedup every 30 seconds.
   - Constants `SPEEDUP_INTERVAL_SECONDS = 30.0` and `SPEEDUP_FACTOR = 0.9`.
   - `speedup_multiplier(elapsed)` returns `SPEEDUP_FACTOR ** floor(elapsed / interval)`.
   - `current_gravity(level, difficulty, elapsed)` combines level base, difficulty factor, and speedup multiplier. Consumed by `apply_gravity`, which also increments `state.elapsed_seconds`.

4. High-score level + difficulty + filter.
   - Entries gain optional `level: int` and `difficulty: str` fields. `normalize` preserves them; `insert(..., level=, difficulty=)` writes them. Backwards-compatible with legacy entries that lack these fields.
   - `filter_by_difficulty(entries, difficulty | None)` powers the boot-screen filter cursor (All + each difficulty).
   - Renderer shows level and difficulty columns on the boot high-score screen plus the active filter label.

### Architecture impact
- Domain: added `difficulty.py`; `ScoreState` gains `score_multiplier`; `GameState` gains `difficulty` and `elapsed_seconds`; `scoring.py` gains `speedup_multiplier` and `current_gravity`; `apply_gravity` switches to `current_gravity`.
- App: added `difficulty_select.py`; `AppController` gains `DIFFICULTY_SELECT` mode plus a `highscore_filter` cursor; `GameService.start_new_game(difficulty)` plumbs the difficulty in and `record_score_if_eligible` persists level + difficulty.
- Infra: `pygame_renderer.py` gains difficulty selector screen and extended HUD + high-score columns; `highscores.py` extended with `filter_by_difficulty` and structured `_coerce_entry`.

### Quality gate snapshot (post-v1.2)
- 150 tests passing (unit + integration).
- Coverage 96.81% (>= 96% gate).
- Ruff, Black, Mypy all clean.

## v1.3 — Natural-gravity soft-lock window (delivered)
- Added `SOFT_LOCK_DELAY_SECONDS = 0.5` in `domain/constants.py`. The classic-Tetris-style window for natural landings is intentionally longer than the snappy hard-drop slide window (`HARD_DROP_LOCK_DELAY_SECONDS = 0.18`).
- Removed the auto-lock branch from `domain/rules.apply_gravity`. When the piece can't move down, gravity simply resets `time_since_gravity` and breaks — locking is now exclusively the service's responsibility. The `bag` parameter is retained for signature stability.
- `app/game_service.GameService.tick` now opens a soft-lock window whenever the active piece is resting on its support, both before applying gravity (already at rest) and immediately after (just touched down this tick).
- New `_active_lock_window` field records the length of the currently open window. `_refresh_lock_pending` restores `lock_delay_remaining` to this value on a successful nudge, so hard-drop refreshes stay short (0.18s) and natural-landing refreshes stay generous (0.5s). `_lock_now` and `start_new_game` reset it to 0.
- Tests: replaced `test_apply_gravity_locks_when_at_bottom` with `test_apply_gravity_does_not_lock_when_at_bottom`; added three soft-lock service tests (window opens on natural landing, cancels when player slides off a ledge, expires and locks eventually).

### Quality gate snapshot (post-v1.3)
- 153 tests passing (unit + integration).
- Coverage 96.66% (>= 96% gate).
- Ruff, Black, Mypy all clean.

## v1.4 — Name-entry fix + combo scoring multiplier (delivered)

Goals: fix a usability bug in the name-entry screen and reward players for chaining line-clearing drops together, both numerically and visually.

### Features
1. Name entry controls cleaned up.
   - Up (`ROTATE_CW`) cycles the current letter forward, Down (`SOFT_DROP`) cycles it backward.
   - Left/Right move the cursor between the three slots and are now **clamped** at both ends — no more auto-commit when pressing Right at the last slot.
   - Enter (`CONFIRM`) submits the whole name immediately. Esc (`CANCEL`) still skips saving and returns to the boot high-score screen.
   - `NameEntryState.cursor_next` no longer auto-commits at the last slot; a new explicit `commit()` helper marks the state for submission.

2. Combo scoring multiplier.
   - New constant `COMBO_BONUS_PER_STEP = 50` in `domain/constants.py`.
   - `ScoreState` gains `combo: int` (running streak total) and `last_combo_bonus: int` (debug/HUD readout). On each call to `add_line_clear(lines)`:
     - If `lines == 0`, reset `combo` to 0 and award nothing.
     - Otherwise, add `lines` to `combo` (so a triple clear jumps the combo by 3) and award `_scaled(50 * combo * (level + 1))` on top of the existing base line score.
   - The bonus passes through the existing `_scaled()` helper, so it inherits the difficulty multiplier automatically.

3. Glowing HUD combo display.
   - `_draw_hud` now special-cases the `Combo` line. The text becomes `Combo: xN ****` where the sparkle count equals the combo value (capped at 12).
   - When the combo is positive, the line is rendered through a new `_draw_glow_text` helper that draws the text in a bright yellow `(255, 240, 140)` as multiple offset ghost glyphs (the glow halo) and then the main accent-coloured text on top. The halo radius and alpha both scale with the combo value, and a small wall-clock pulse (`pygame.time.get_ticks()`) animates the brightness so the line shimmers each frame.

### Architecture impact
- Domain: `ScoreState.combo`, `ScoreState.last_combo_bonus`, and the rewritten `add_line_clear`. `COMBO_BONUS_PER_STEP` constant added. No new modules.
- App: `NameEntryState.cursor_next` clamps and `commit()` is added. `AppController._handle_name_entry` rewired to the new key intents and a single-press `CONFIRM` submission.
- Infra: `pygame_renderer.py` gains `_sparkles_for` and `_draw_glow_text`; `_draw_hud` rebuilt as a list of `(text, glow)` tuples so the combo line can be styled differently.

### Quality gate snapshot (post-v1.4)
- 159 tests passing (unit + integration).
- Coverage 96.67% (>= 96% gate).
- Ruff, Black, Mypy all clean.

## v1.5 — Next-piece preview + swap-with-next (delivered)

### Goals
1. Show the upcoming tetromino in the top-right HUD area so the player can plan ahead.
2. Allow the player to swap the active piece with the next piece in-place using the Up arrow key. The swap must be rejected when the upcoming piece would not fit at the active piece's current row/column (rotation reset to 0).

### Changes
1. Domain queue + swap.
   - `GameState` gains `next: PieceType | None = None`.
   - New helper `_spawn_from_queue(state, bag)` lazily primes `state.next` (if `None`), spawns that type via `spawn_piece`, then refills `state.next` from the bag. Used by `lock_and_advance`, the no-hold branch of `hold_piece`, and `GameService.start_new_game` so the queue stays consistent.
   - New function `swap_with_next(state) -> bool` swaps `state.active.piece_type` with `state.next` at the active piece's current row/col with rotation reset to 0, checking `board.can_place` first. Returns False (no-op) when there's no active or queued piece, the game is over, or the swap would collide.

2. Command + service wiring.
   - New `Command.SWAP_NEXT = "swap_next"`.
   - `GameService.handle` adds an `elif` for `SWAP_NEXT` that runs only when no lock is pending; on a successful swap it calls `_refresh_lock_pending()` so the soft-lock window is recomputed for the new shape.

3. Input rebinding.
   - `DEFAULT_KEY_MAP` keeps **Up = `ROTATE_CW`**. Enter (`K_RETURN`/`K_KP_ENTER`) remains globally bound to `CONFIRM`; the `AppController._handle_playing` branch translates `CONFIRM` into `Command.SWAP_NEXT` so Enter triggers the swap during play while menus continue to use Enter as their confirm key.
   - `AppController._handle_name_entry` still maps `ROTATE_CW` to `name_entry.letter_up` (the v1.4 alphabet-scroll behaviour).

4. HUD preview.
   - `pygame_renderer._draw_hud` now calls a new `_draw_next_preview(next_type, x, y)` first, which draws a "NEXT" label and a 4×2 cell panel showing `piece_cells(state.next, 0)` filled with `COLORS[state.next]`. The remaining HUD text starts below the preview panel.

### Architecture impact
- Domain: new `GameState.next`, helper `_spawn_from_queue`, public `swap_with_next`. Existing call sites refactored to use the queue.
- App: new `Command.SWAP_NEXT`, service handler branch, name-entry mapping update. No new modules.
- Infra: `pygame_input.py` key map updated; `pygame_renderer.py` gains `_draw_next_preview` and shifts other HUD lines below it.

### Quality gate snapshot (post-v1.5)
- 163 tests passing (unit + integration).
- Coverage 96.11% (>= 96% gate).
- Ruff, Black, Mypy all clean.
