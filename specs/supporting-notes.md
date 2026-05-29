# Supporting Notes

## Persistence Design
- Config file: versioned JSON object with validated keys and defaults merge.
- Highscore file: versioned JSON list/object with top-N insertion policy.
- Storage strategy: write to temporary file then atomic replace.
- Recovery strategy: if file is missing or malformed, recreate from defaults and continue without crash.

## Data Path Strategy
Primary Linux target:
- Use XDG-compliant user data path when available.
Fallback:
- Use a local application data directory strategy for non-XDG environments.

## Code Quality Baseline
- Type hints required on public functions and key domain internals.
- Prefer dataclasses and typed value objects in domain layer.
- Keep side effects at boundaries (adapters/services), not in pure rule modules.

## Planned Tooling
- Runtime: pygame
- Testing: pytest, pytest-cov
- Linting: ruff
- Formatting: black
- Typing: mypy
- Automation: pre-commit, CI workflow

## Multiplayer Readiness Without Overbuilding
- Keep multiplayer-related abstractions limited to practical contracts needed by v1.
- Do not implement network transport, synchronization loops, or remote session state.
- Preserve a composition-root approach so future adapters can be introduced cleanly.

## Test Reliability Notes
- Inject random generators for deterministic piece sequence tests.
- Inject timing source to reliably test gravity/tick transitions.
- Keep integration tests narrow, deterministic, and fast for CI.
