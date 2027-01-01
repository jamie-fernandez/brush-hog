# 📜 Changelog

All notable changes to **TreeBranch** are documented in this file.

This project adheres to [Semantic Versioning](https://semver.org/) and [Conventional Commits](https://www.conventionalcommits.org/), with entries generated automatically via `uv run cz bump`.

## v1.0.1 (2027-01-01)

### 🐛 Bug Fixes

- **docs**: use absolute GitHub URLs in README so links work on PyPI

## v1.0.0 (2027-01-01)

### ✨ Features

- Initial stable release of `treebranch` (`TreeBranch`, `TQ`, and custom exceptions).
- Zero-dependency fluent, immutable, lazy query engine for nested Python dictionaries and JSON payloads.
- 25+ double-underscore (`__`) lookup operators with composable `TQ` boolean expressions (`&`, `|`, `~`).
- Cycle-safe deep traversal (`.at()`, `.find()`, `.find_where()`, `.walk()`, `.each()`, `.flatten()`), reshaping, and numeric aggregations.
- Strict Python 3.10–3.13 typing (`py.typed`, `mypy --strict`).
