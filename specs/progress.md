# Petris Progress Tracker

This file is the canonical progress log for implementation work.

## Current Status
- Overall: **v1.5 next-piece preview + swap-with-next on Up complete and verified locally**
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

7. v1.1 Arcade polish features — **Done**
   - Held-down soft drop: holding Down repeats the soft-drop command via the input adapter's custom auto-repeat (150 ms initial, 45 ms interval) for fast descent without bypassing rules.
   - Hard-drop slide window: Space positions the piece at the ghost row but does NOT lock immediately. A short lock-delay window (`HARD_DROP_LOCK_DELAY_SECONDS = 0.18`) lets the player nudge left/right/rotate one or more cells. Pressing Down inside the window locks immediately; sliding the piece off its support cancels the pending lock.
   - Quit confirmation: pressing Q from any screen opens a modal Quit dialog with Yes/No buttons. Left/Right toggles selection, Enter confirms, Esc cancels back to the previous mode. Pressing Q a second time inside the dialog force-exits.
   - Boot/death high-score screen with 3-letter name entry: app boots into a high-score view (`AppMode.BOOT_HIGHSCORES`). After game-over, qualifying scores enter `AppMode.NAME_ENTRY` (arcade-style A-Z letter cycler with three slots). Non-qualifying scores return straight to the high-score view.

8. v1.2 Difficulty and progressive speedup — **Done**
   - `Difficulty` enum (`easy`, `normal`, `hard`, `insane`) with per-difficulty gravity factor and score multiplier (`src/petris/domain/difficulty.py`).
   - New `AppMode.DIFFICULTY_SELECT` between boot and PLAYING. Boot Enter/Space opens it; Left/Right cycle; Enter starts a new game at the chosen difficulty; Esc returns to boot.
   - Scoring multiplier is applied to all earned points (line clears, soft drop, hard drop) via `ScoreState.score_multiplier`.
   - Every `SPEEDUP_INTERVAL_SECONDS = 30` seconds of elapsed play, gravity is multiplied by `SPEEDUP_FACTOR = 0.9` (faster). Implemented in `petris.domain.scoring.current_gravity` and consumed by `apply_gravity`.
   - Highscore entries gain optional `level` and `difficulty` fields. `insert(..., level=, difficulty=)` records them and `filter_by_difficulty(entries, difficulty | None)` powers the boot-screen filter (All + each difficulty).
   - Renderer additions: difficulty selector screen, in-HUD difficulty/speed-tier/time display, level + difficulty columns on the high-score screen with the active filter label.

9. v1.3 Natural-gravity soft-lock window — **Done**
   - New constant `SOFT_LOCK_DELAY_SECONDS = 0.5` for natural landings (longer than the 0.18s hard-drop slide window).
   - `apply_gravity` no longer auto-locks; locking is owned entirely by `GameService.tick`, which opens a soft-lock window whenever the active piece is resting on its support (already at rest at the start of the tick, or just touched down after gravity ran).
   - Service tracks `_active_lock_window` per window so nudges inside the window refresh to the original length (hard-drop refreshes stay short; soft-lock refreshes stay generous). A nudge that slides the piece off its support cancels the pending lock.

10. v1.4 Name-entry fix + combo scoring + glow — **Done**
    - Name-entry controls reworked so Up/Down scroll the alphabet, Left/Right move the cursor (clamped, no auto-commit), Enter submits, Esc cancels. `NameEntryState.cursor_next` no longer auto-commits at the last slot; added an explicit `commit()` helper. Renderer hint updated.
    - Combo scoring multiplier added: `ScoreState.combo` accumulates the total lines cleared in the current streak (a single clear of N lines bumps the combo by N, multiple clears in a row keep adding). Each clearing lock now awards `50 × combo × (level + 1)` on top of the existing line-clear base, scaled by the difficulty multiplier. A non-clearing lock resets the combo to 0. Constant: `COMBO_BONUS_PER_STEP = 50`.
    - HUD `Combo: xN` line shows a sparkle trail (`*` characters, capped at 12) whose length grows with the combo. When the combo is positive, the line is drawn with a pulsing yellow halo (multi-offset ghost glyphs) whose alpha and radius scale with the combo value.

11. v1.5 Next-piece preview + swap-with-next — **Done**
    - Added `GameState.next: PieceType | None` and an internal `_spawn_from_queue(state, bag)` helper that lazily primes the queue then advances it. `lock_and_advance`, the no-hold branch of `hold_piece`, and `GameService.start_new_game` now consume from the queue so the HUD preview is always accurate.
    - New domain function `swap_with_next(state)`: swaps the active piece's type with `state.next` at the current row/col with rotation reset to 0; returns False (no-op) when there is no active or queued piece, the game is over, or the swapped piece would collide.
    - New `Command.SWAP_NEXT` wired through `GameService.handle` (refreshes the lock-pending state on success). Default key map keeps **Up = Rotate CW**; in PLAYING mode the `AppController` routes **Enter (CONFIRM) → SWAP_NEXT** so Enter swaps with the upcoming piece, while menus/dialogs continue to use Enter as their confirm key.
    - Renderer draws a small **NEXT** preview panel at the top of the HUD (4×2 cell grid showing the upcoming piece in its canonical colour); other HUD lines flow below it.

## Quality Gate Targets
- Ruff lint: **Passing**
- Black format check: **Passing**
- Mypy type check (strict): **Passing**
- Pytest unit + integration: **163/163 passing**
- Coverage: **96.11% (>= 96% required)**

## Progress Log
- 2026-05-29: Added implementation plan, progress tracker, supporting docs, and initial README.
- 2026-05-29: Implemented domain layer, application layer, infrastructure adapters, composition root.
- 2026-05-29: Added full unit and integration test suite. Verified ruff, black, mypy, and pytest+coverage all pass locally inside `.venv`.
- 2026-05-30: v1.1 arcade-polish pass — added `AppController` state machine and `AppMode`, `NameEntryState`, hard-drop lock-delay window, held-key auto-repeat, Q-quit confirmation dialog, and boot/death high-score screen with 3-letter name entry. New commands `QUIT_REQUEST`, `CONFIRM`, `CANCEL`. Renderer extended for the new screens. 129 tests pass at 96.43% coverage; ruff/black/mypy all clean.
- 2026-05-29: v1.2 difficulty pass — added `Difficulty` enum, boot-screen difficulty selector (`AppMode.DIFFICULTY_SELECT`), per-difficulty gravity factor and score multiplier, 30-second progressive speedup, level + difficulty fields and filtering on high scores, expanded HUD and high-score screen. 150 tests pass at 96.81% coverage; ruff/black/mypy all clean.
- 2026-05-29: v1.3 natural-landing soft-lock window — added `SOFT_LOCK_DELAY_SECONDS = 0.5`; decoupled `apply_gravity` from auto-locking so the service can open a soft-lock window when a piece touches down by gravity (or sits resting at the start of a tick). Window length is tracked per-window so nudges refresh to the original length (hard-drop slide stays 0.18s, natural landing 0.5s). 153 tests pass at 96.66% coverage; ruff/black/mypy all clean.
- 2026-05-29: v1.4 name-entry controls + combo scoring multiplier with glowing HUD — fixed name entry so Up/Down scroll the alphabet, Left/Right move the cursor (clamped), Enter submits immediately. Added `COMBO_BONUS_PER_STEP = 50` and a combo system on `ScoreState`: every clearing lock adds the number of lines cleared to a running `combo` and awards `50 × combo × (level + 1)` (scaled by difficulty multiplier) on top of the base line score; non-clearing locks reset it. HUD `Combo` line now shows a sparkle trail and a pulsing halo whose strength grows with the combo. 159 tests pass at 96.67% coverage; ruff/black/mypy all clean.
- 2026-05-30: v1.5 next-piece preview + swap-with-next — added `GameState.next` and a `_spawn_from_queue` helper so `lock_and_advance`, the no-hold branch of `hold_piece`, and `GameService.start_new_game` all consume from a real queue. New `swap_with_next` domain function and `Command.SWAP_NEXT` perform an in-place swap of the active piece with the queued piece (rotation reset to 0); the swap is rejected if the upcoming piece would collide at the current location. Up stays bound to Rotate CW; in PLAYING mode the controller routes Enter (CONFIRM) to `SWAP_NEXT` so Enter triggers the swap, while menus keep using Enter to confirm. Renderer draws a NEXT preview panel at the top of the HUD. 163 tests pass at 96.11% coverage; ruff/black/mypy all clean.

## Risks and Watchlist
- Pygame adapters are not unit-tested (omitted from coverage); manual smoke test recommended before any UI changes.
- Simple rotation (no SRS wall kicks) by design — revisit if play-feel feedback warrants it.
- Future multiplayer work will require introducing a session/event layer; current contracts are designed to allow it without touching domain logic.

## Next Actions
1. Initial manual playtest run on a desktop.
2. Optional: add audio assets and wire through a thin Pygame audio adapter.
3. When multiplayer is scheduled: introduce a `Session`/`Event` boundary and a network adapter — domain code should remain untouched.
