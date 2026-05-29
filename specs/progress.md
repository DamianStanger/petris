# Petris Progress Tracker

This file is the canonical progress log for implementation work.
Update this document on every meaningful milestone.

## Current Status
- Overall: Not started
- Last updated: 2026-05-29

## Milestones
1. Baseline and tooling
- Status: Not started
- Notes: Pending initial scaffolding.

2. Domain core
- Status: Not started
- Notes: Pending rules and model implementation.

3. Application orchestration
- Status: Not started
- Notes: Pending domain completion.

4. Infrastructure adapters
- Status: Not started
- Notes: Pending app contracts.

5. Test completion and hardening
- Status: Not started
- Notes: Coverage gate target is 96%.

6. Documentation and release readiness
- Status: In progress
- Notes: Initial README and specs added.

## Quality Gate Targets
- Ruff lint: Required
- Black format check: Required
- Mypy type check: Required
- Pytest unit tests: Required
- Pytest integration tests: Required
- Coverage: >= 96%

## Progress Log
- 2026-05-29: Added implementation plan, progress tracker, supporting quality/architecture specs, and initial README.

## Risks and Watchlist
- Keep architecture seams small to avoid over-engineering before multiplayer work begins.
- Maintain deterministic tests to avoid flaky CI runs.
- Keep rendering/input concerns out of domain logic.

## Next Actions
1. Scaffold Python project layout and toolchain config.
2. Add CI and pre-commit baseline.
3. Start domain model and rules implementation with unit tests first.
