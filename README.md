<div align="center">

# 🌿 TreeBranch

**Zero-dependency, fluent Python queries for messy, deeply nested dictionaries and JSON payloads.**

*Cut through nested JSON without brittle JSONPath strings or heavyweight DataFrames.*

<p>
  <a href="https://pypi.org/project/treebranch/"><img src="https://img.shields.io/pypi/v/treebranch?color=009688&logo=pypi&logoColor=white" alt="PyPI Version"></a>
  <a href="https://github.com/jamie-fernandez/treebranch/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/jamie-fernandez/treebranch/ci.yml?branch=main&label=CI&logo=githubactions&logoColor=white" alt="CI Status"></a>
  <a href="https://jamie-fernandez.github.io/treebranch/"><img src="https://img.shields.io/github/actions/workflow/status/jamie-fernandez/treebranch/docs.yml?branch=main&label=docs&logo=materialformkdocs&logoColor=white" alt="Docs Status"></a>
  <a href="https://jamie-fernandez.github.io/treebranch/"><img src="https://img.shields.io/badge/coverage-91%25-brightgreen?logo=pytest&logoColor=white" alt="Test Coverage"></a>
  <a href="https://pypi.org/project/treebranch/"><img src="https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13-3776AB?logo=python&logoColor=white" alt="Supported Python Versions"></a>
  <a href="https://github.com/jamie-fernandez/treebranch/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/dependencies-0-009688" alt="Zero Dependencies"></a>
  <a href="https://mypy-lang.org/"><img src="https://img.shields.io/badge/typing-strict%20mypy-2A6DB2" alt="Strict Mypy Typing"></a>
  <a href="https://github.com/jamie-fernandez/treebranch/blob/main/LICENSE"><img src="https://img.shields.io/github/license/jamie-fernandez/treebranch?color=blue" alt="MIT License"></a>
</p>

<p>
  <a href="https://jamie-fernandez.github.io/treebranch/"><strong>📖 Documentation</strong></a>
  ·
  <a href="https://jamie-fernandez.github.io/treebranch/reference/api/"><strong>📚 API Reference</strong></a>
  ·
  <a href="https://github.com/jamie-fernandez/treebranch/blob/main/CHANGELOG.md"><strong>📜 Changelog</strong></a>
  ·
  <a href="https://github.com/jamie-fernandez/treebranch/issues"><strong>🐛 Report a Bug</strong></a>
  ·
  <a href="https://github.com/jamie-fernandez/treebranch/blob/main/CONTRIBUTING.md"><strong>🤝 Contributing</strong></a>
</p>

</div>

---

## ✨ Why TreeBranch?

Real-world API responses and webhooks are deeply nested, inconsistent, and full of `None`s and missing keys. Writing defensive loops by hand gets ugly fast.

### ❌ Before: Defensive nested loops

```python
flagged = []
for region in payload.get("regions") or []:
    for account in region.get("accounts") or []:
        if account.get("tier") != "enterprise":
            continue
        for inv in account.get("invoices") or []:
            amount = inv.get("amount")
            if (
                inv.get("status") in {"overdue", "disputed"}
                and isinstance(amount, (int, float))
                and amount >= 1000
            ):
                flagged.append(
                    {
                        "id": inv.get("id"),
                        "status": inv.get("status"),
                        "amount": amount,
                        "currency": inv.get("currency"),
                    }
                )
flagged.sort(key=lambda x: x["amount"], reverse=True)
```

### ✅ After: One fluent `TreeBranch` pipeline

```python
from treebranch import TQ, TreeBranch

flagged = (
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
# [
#     {"id": "inv-4", "status": "disputed", "amount": 8200.0, "currency": "EUR"},
#     {"id": "inv-1", "status": "overdue", "amount": 4500.0, "currency": "USD"},
# ]
```

> See the full sample payload in [examples/invoices.json](https://github.com/jamie-fernandez/treebranch/blob/main/examples/invoices.json) or run [examples/quickstart.py](https://github.com/jamie-fernandez/treebranch/blob/main/examples/quickstart.py).

---

## 🚀 Key Highlights

- 🪶 **Zero dependencies** — Pure Python 3.10+ standard library.
- ⚡ **Lazy & short-circuiting** — Immutable generator pipelines that stop early on `.first()`, `.exists()`, and `.take()`.
- 🛡️ **Dirty-data safe** — Handles missing keys, `None`, mixed types, and cyclic data without crashing.
- 🔍 **Expressive filtering** — Nested `__` lookups with composable `TQ` boolean expressions.
- 🧬 **Strictly typed** — Full `py.typed` annotations verified with `mypy --strict`.

---

## ⚖️ How TreeBranch Compares

| Capability | 🌿 TreeBranch | Raw Python Loops | JSONPath / JMESPath | Pandas |
| :--- | :---: | :---: | :---: | :---: |
| **Zero dependencies** | ✅ | ✅ | ❌ | ❌ |
| **No brittle query strings** | ✅ | ✅ | ❌ | ✅ |
| **Safe on missing keys / `None` / mixed types** | ✅ | ❌ (manual) | ⚠️ varies | ⚠️ NaN coercion |
| **Lazy & short-circuiting on large JSON** | ✅ | ⚠️ manual | ❌ | ❌ |
| **Cycle-safe recursive traversal** | ✅ | ❌ (manual) | ❌ | ❌ |
| **IDE autocomplete & `mypy --strict`** | ✅ | ✅ | ❌ | ⚠️ partial |

---

## 📦 Installation

```bash
uv add treebranch
```

Or with `pip`:

```bash
pip install treebranch
```

---

## 🧭 Feature Tour

| Area | Highlights |
| :--- | :--- |
| **Inputs** | `TreeBranch(data)`, `.from_json(raw)`, `.from_file(path)`, `.from_iter(items)` |
| **Traversal** | `.at(*keys)`, `.find(key)`, `.find_where(...)`, `.walk()`, `.each()`, `.flatten()` |
| **Filtering** | `.where()`, `.exclude()`, and composable `TQ` boolean expressions (`&`, `\|`, `~`) |
| **Operators** | 25+ `__` lookups including `gte`, `between`, `icontains`, `regex`, `exists`, `isnull`, `has_all`, `len_gt` |
| **Reshaping** | `.pluck()`, `.select()`, `.omit()`, `.map()`, `.flat_map()`, `.unique()`, `.compact()`, `.sort_by()`, `.take()`, `.skip()`, `.slice()` |
| **Terminals** | `.all()`, `.first()`, `.last()`, `.one()`, `.count()`, `.exists()`, `.group_by()`, `.index_by()`, `.sum()`, `.avg()`, `.min()`, `.max()`, `.stats()` |

👉 **Explore the full guides and API reference in the [Documentation](https://jamie-fernandez.github.io/treebranch/).**

---

## 🧪 Supported Versions & Quality

| Check | Status |
| :--- | :--- |
| **Python versions** | 3.10, 3.11, 3.12, 3.13 (tested in CI on every commit) |
| **Runtime dependencies** | 0 (pure Python stdlib) |
| **Test coverage** | 91% (`pytest`) |
| **Type safety** | `mypy --strict` + PEP 561 `py.typed` |
| **Lint & formatting** | `ruff check` + `ruff format` |

---

## 🛠️ Development

```bash
uv sync
uv run prek install --hook-type pre-commit --hook-type commit-msg
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest -v
```

See [CONTRIBUTING.md](https://github.com/jamie-fernandez/treebranch/blob/main/CONTRIBUTING.md) for pull request guidelines and [SECURITY.md](https://github.com/jamie-fernandez/treebranch/blob/main/SECURITY.md) for reporting vulnerabilities.

## 📄 License

Distributed under the [MIT License](https://github.com/jamie-fernandez/treebranch/blob/main/LICENSE).
