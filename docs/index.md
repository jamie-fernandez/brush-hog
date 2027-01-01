# 🌿 Bushwhacker

*Zero-dependency, fluent Python 3.10+ queries for messy, deeply nested dictionaries and JSON payloads.*

[![CI Status](https://img.shields.io/github/actions/workflow/status/jamie-fernandez/bushwhacker/ci.yml?branch=main&label=CI&logo=githubactions&logoColor=white)](https://github.com/jamie-fernandez/bushwhacker/actions/workflows/ci.yml)
[![Test Coverage](https://img.shields.io/badge/coverage-91%25-brightgreen?logo=pytest&logoColor=white)](https://github.com/jamie-fernandez/bushwhacker)
[![Supported Python Versions](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13-3776AB?logo=python&logoColor=white)](https://pypi.org/project/bushwhacker/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-009688)](https://github.com/jamie-fernandez/bushwhacker/blob/main/pyproject.toml)
[![Strict Mypy Typing](https://img.shields.io/badge/typing-strict%20mypy-2A6DB2)](https://mypy-lang.org/)
[![MIT License](https://img.shields.io/github/license/jamie-fernandez/bushwhacker?color=blue)](https://github.com/jamie-fernandez/bushwhacker/blob/main/LICENSE)

---

## ✨ Why Bushwhacker?

- 🪶 **Zero dependencies** — Pure Python 3.10+ standard library.
- ⚡ **Lazy & short-circuiting** — Immutable generator pipelines that stop early on `.first()`, `.exists()`, and `.take()`.
- 🛡️ **Dirty-data safe** — Handles missing keys, `None`, mixed types, and cyclic data without crashing.
- 🔍 **Expressive filtering** — Nested `__` lookups with composable `BQ` boolean expressions.
- 🧬 **Strictly typed** — Full `py.typed` annotations verified with `mypy --strict`.

## 📦 Installation

```bash
uv add bushwhacker
```

Or with `pip`:

```bash
pip install bushwhacker
```

## 🚀 Quick Start

```python
from bushwhacker import BQ, Bushwhacker

flagged_invoices = (
    Bushwhacker(payload)
    .find("accounts")
    .each()
    .where(tier="enterprise")
    .at("invoices")
    .each()
    .where(BQ(status="overdue") | BQ(status="disputed"), amount__gte=1000)
    .sort_by("amount", reverse=True)
    .select("id", "status", "amount", "currency")
    .all()
)
```

!!! tip "Why `BQ`?"
    Boolean expressions use `BQ` (Bushwhacker Query) so the symbol stays unmistakable anywhere in a file and avoids collisions with common `Q` imports.

## 🧭 Next Steps

- 🌲 **[Queries & Pipelines](guide/queries.md)** — Entry points, deep traversal, reshaping, and terminal aggregations.
- 🔎 **[Lookups & BQ Expressions](guide/lookups.md)** — Complete operator reference and boolean composition.
- 📚 **[API Reference](reference/api.md)** — Auto-generated signatures and docstrings for every public class and method.
