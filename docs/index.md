---
title: TreeBranch — Zero-Dependency Python Nested JSON & Dict Queries
description: Query, filter, reshape, and aggregate messy, deeply nested Python dictionaries and JSON payloads with zero dependencies and strict typing.
hide:
  - navigation
---

# 🌿 TreeBranch

*Zero-dependency, fluent Python 3.10+ queries for messy, deeply nested dictionaries and JSON payloads.*

[![CI Status](https://img.shields.io/github/actions/workflow/status/jamie-fernandez/treebranch/ci.yml?branch=main&label=CI&logo=githubactions&logoColor=white)](https://github.com/jamie-fernandez/treebranch/actions/workflows/ci.yml)
[![Test Coverage](https://img.shields.io/badge/coverage-91%25-brightgreen?logo=pytest&logoColor=white)](https://github.com/jamie-fernandez/treebranch)
[![Supported Python Versions](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13-3776AB?logo=python&logoColor=white)](https://pypi.org/project/treebranch/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-009688)](https://github.com/jamie-fernandez/treebranch/blob/main/pyproject.toml)
[![Strict Mypy Typing](https://img.shields.io/badge/typing-strict%20mypy-2A6DB2)](https://mypy-lang.org/)
[![MIT License](https://img.shields.io/github/license/jamie-fernandez/treebranch?color=blue)](https://github.com/jamie-fernandez/treebranch/blob/main/LICENSE)

---

## ✨ Why TreeBranch?

- 🪶 **Zero dependencies** — Pure Python 3.10+ standard library.
- ⚡ **Lazy & short-circuiting** — Immutable generator pipelines that stop early on `.first()`, `.exists()`, and `.take()`.
- 🛡️ **Dirty-data safe** — Handles missing keys, `None`, mixed types, and cyclic data without crashing.
- 🔍 **Expressive filtering** — Nested `__` lookups with composable `TQ` boolean expressions.
- 🧬 **Strictly typed** — Full `py.typed` annotations verified with `mypy --strict`.

## 📦 Installation

=== "uv"

    ```bash
    uv add treebranch
    ```

=== "pip"

    ```bash
    pip install treebranch
    ```

## 🚀 Quick Start

Suppose you have a nested billing payload with regions, accounts, and invoices (see [`examples/invoices.json`](https://github.com/jamie-fernandez/treebranch/blob/main/examples/invoices.json) and [`examples/quickstart.py`](https://github.com/jamie-fernandez/treebranch/blob/main/examples/quickstart.py)):

```python
payload = {
    "tenant": "acme-corp",
    "regions": [
        {
            "name": "us-east",
            "accounts": [
                {
                    "id": "acc-1",
                    "tier": "enterprise",
                    "invoices": [
                        {"id": "inv-1", "status": "overdue", "amount": 4500.0, "currency": "USD"},
                        {"id": "inv-2", "status": "paid", "amount": 1200.0, "currency": "USD"},
                    ],
                },
                {
                    "id": "acc-2",
                    "tier": "starter",
                    "invoices": [
                        {"id": "inv-3", "status": "overdue", "amount": 99.0, "currency": "USD"},
                    ],
                },
            ],
        },
        {
            "name": "eu-central",
            "accounts": [
                {
                    "id": "acc-3",
                    "tier": "enterprise",
                    "invoices": [
                        {"id": "inv-4", "status": "disputed", "amount": 8200.0, "currency": "EUR"},
                    ],
                },
            ],
        },
    ],
}
```

Query all overdue or disputed invoices of at least `1000` across enterprise accounts, sorted highest first:

```python
from treebranch import TQ, TreeBranch

flagged_invoices = (
    TreeBranch(payload)
    .find("accounts")
    .each()
    .where(tier="enterprise")
    .at("invoices")
    .each()
    .where(TQ(status="overdue") | TQ(status="disputed"), amount__gte=1000)
    .sort_by("amount", reverse=True)
    .select("id", "status", "amount", "currency")
    .all()
)
```

Result:

```python
[
    {"id": "inv-4", "status": "disputed", "amount": 8200.0, "currency": "EUR"},
    {"id": "inv-1", "status": "overdue", "amount": 4500.0, "currency": "USD"},
]
```

You can also load directly from disk with `TreeBranch.from_file("examples/invoices.json")`.

!!! tip "Why `TQ`?"
    Boolean expressions use `TQ` (TreeBranch Query) so the symbol stays unmistakable anywhere in a file and avoids collisions with common `Q` imports.

## 🧭 Explore the Docs

- ✨ **[Features](features.md)** — Full capabilities and how TreeBranch compares to raw loops, JSONPath, and Pandas.
- 📘 **[Guides](guides/index.md)** — Working examples for inputs, traversal, filtering, reshaping, aggregations, and real-world cookbook recipes.
- 📚 **[Reference](reference/api.md)** — Auto-generated API reference with full type signatures.
- 📜 **[Changelog](changelog.md)** — Release history and notable changes.
