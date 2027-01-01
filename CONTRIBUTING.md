# Contributing to Bushwhacker

Thank you for contributing to `bushwhacker`. This project has a single maintainer, so clear issues and focused pull requests help keep reviews fast.

## Before You Start

- **Bug reports and feature requests:** Open a GitHub issue with a minimal reproduction or use case before starting large changes.
- **Security vulnerabilities:** Do not open a public issue. Follow [SECURITY.md](SECURITY.md) to report vulnerabilities privately.
- **Zero-dependency rule:** `bushwhacker` has no runtime dependencies. Do not add third-party packages to `[project.dependencies]`.

## Local Setup

`bushwhacker` uses [uv](https://docs.astral.sh/uv/) and supports Python 3.10+.

1. Fork and clone the repository:
   ```bash
   git clone git@github.com:<your-username>/bushwhacker.git
   cd bushwhacker
   ```
2. Install development dependencies:
   ```bash
   uv sync
   ```
3. Install Git hooks via [prek](https://github.com/j178/prek) (runs Ruff lint/format on commit and Commitizen on `commit-msg`):
   ```bash
   uv run prek install --hook-type pre-commit --hook-type commit-msg
   ```

## Running Checks

Run all checks locally before pushing:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest -v
uv run prek run --all-files
```

CI runs these checks across Python 3.10, 3.11, 3.12, and 3.13.

## Commit Message Standard

This repository enforces [Conventional Commits](https://www.conventionalcommits.org/) via [Commitizen](https://commitizen-tools.github.io/commitizen/). Every commit in a pull request is validated by the `Conventional Commits` CI check.

Use the interactive prompt or write messages in `<type>(<optional-scope>): <description>` format:

```bash
uv run cz commit
```

Common types:
- `feat:` — new user-facing feature
- `fix:` — bug fix
- `docs:` — documentation changes only
- `refactor:` — code restructuring without behavior change
- `test:` — adding or updating tests
- `chore:` — maintenance, tooling, or dev dependency updates
- `ci:` — GitHub Actions or CI configuration changes

## Pull Request Checklist

Before opening a pull request against `main`, confirm that:

- Your branch is up to date with `main`.
- All new behavior and bug fixes include unit tests under `tests/`.
- `uv run ruff check .`, `uv run mypy src`, and `uv run pytest -v` pass with zero errors.
- Every commit message follows Conventional Commits.
- No runtime dependencies were added to `pyproject.toml`.

Note: For security, GitHub Actions workflows on pull requests from external forks wait for maintainer approval before running.
