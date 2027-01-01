# AGENTS.md

Instructions for AI coding agents working in `bushwhacker`.

## Project Overview

`bushwhacker` is a zero-dependency, fluent Python 3.10+ query library for navigating, filtering, reshaping, and aggregating nested dictionaries and JSON payloads.

### Non-Negotiable Design Invariants
- **Zero runtime dependencies:** `[project.dependencies]` in `pyproject.toml` must stay empty. Use Python 3.10+ standard library modules only.
- **Immutable, lazy pipelines:** Every chainable method on `Bushwhacker` returns a new `Bushwhacker` instance backed by lazy generators. Terminal methods (`.first()`, `.exists()`, `.take()`, etc.) must short-circuit without materializing unnecessary items.
- **Dirty-data resilience:** Missing keys, `None` values, and mixed types must never crash lookups, comparisons, or sorting. Cyclic structures must not cause infinite recursion.
- **Strict static typing:** The package ships `py.typed` and must pass `mypy --strict` targeting Python 3.10+.

## Repository Layout

```text
src/bushwhacker/
├── __init__.py      # Public API exports and __version__
├── exceptions.py    # BushwhackerError hierarchy
├── lookups.py       # Django-style __ lookup parsing and BQ expressions
├── query.py         # Bushwhacker fluent query class and terminal methods
├── traversal.py     # Deep traversal, walk, find, and cycle-safe helpers
└── py.typed         # PEP 561 marker
tests/
├── test_lookups.py  # Unit tests for lookups and BQ expressions
├── test_query.py    # Unit tests for Bushwhacker chaining and terminals
└── test_traversal.py # Unit tests for traversal and cycle safety
```

## Development Commands

Use `uv` for all environment and command execution:

```bash
uv sync                          # Install dev dependencies
uv run ruff check .              # Lint (rules: E, F, I, UP, B, SIM, RUF; line-length 100)
uv run ruff format --check .     # Check formatting
uv run mypy src                  # Strict type check (Python 3.10+)
uv run pytest -v                 # Run test suite
uv run prek run --all-files      # Run all prek Git hooks (Ruff + Commitizen)
uv run cz check --message "..."  # Validate a Conventional Commit message
```

Always run `ruff check .`, `mypy src`, and `pytest -v` before committing or opening a pull request.

## Coding Conventions

- Start modules with `from __future__ import annotations`.
- Match the existing public API surface in `src/bushwhacker/__init__.py` (`__all__`). Update `__all__` and `README.md` if adding public symbols.
- Keep `pyproject.toml` `version` and `src/bushwhacker/__init__.py` `__version__` synchronized on releases.
- Add focused unit tests in the matching `tests/test_*.py` file for every new feature, edge case, or bug fix (including `None`, missing keys, mixed types, and cyclic inputs where relevant).

## Git, Commits, and CI Rules

- **Conventional Commits required:** Every commit must pass Commitizen (`cz_conventional_commits`), e.g. `feat(query): ...`, `fix(lookups): ...`, `docs: ...`, `test: ...`, `chore: ...`, `ci: ...`.
- **Workflow security:** This repository enforces SHA pinning for GitHub Actions (`sha_pinning_required`). Pin any action in `.github/workflows/` to a full 40-character commit SHA with a trailing version comment (for example, `uses: actions/checkout@<sha> # v7.0.1`) and keep top-level `permissions: contents: read`.
- **Protected branches and tags:** `main` requires passing CI across Python 3.10–3.13 plus `Conventional Commits`. Release tags (`v*`) are immutable.
- **Security issues:** Never commit secrets or report vulnerabilities in public issues; direct reporters to `SECURITY.md`.
