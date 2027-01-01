<div align="center">

# 🌿 Bushwhacker

**Zero-dependency, fluent Python queries for messy, deeply nested dictionaries and JSON payloads.**

*Cut through nested JSON without brittle JSONPath strings or heavyweight DataFrames.*

<p>
  <a href="https://github.com/jamie-fernandez/bushwhacker/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/jamie-fernandez/bushwhacker/ci.yml?branch=main&label=CI&logo=githubactions&logoColor=white" alt="CI Status">
  </a>
  <a href="https://jamie-fernandez.github.io/bushwhacker/">
    <img src="https://img.shields.io/github/actions/workflow/status/jamie-fernandez/bushwhacker/docs.yml?branch=main&label=docs&logo=materialformkdocs&logoColor=white" alt="Docs Status">
  </a>
  <a href="https://jamie-fernandez.github.io/bushwhacker/">
    <img src="https://img.shields.io/badge/coverage-91%25-brightgreen?logo=pytest&logoColor=white" alt="Test Coverage">
  </a>
  <a href="https://pypi.org/project/bushwhacker/">
    <img src="https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13-3776AB?logo=python&logoColor=white" alt="Supported Python Versions">
  </a>
  <a href="https://github.com/jamie-fernandez/bushwhacker/blob/main/pyproject.toml">
    <img src="https://img.shields.io/badge/dependencies-0-009688" alt="Zero Dependencies">
  </a>
  <a href="https://mypy-lang.org/">
    <img src="https://img.shields.io/badge/typing-strict%20mypy-2A6DB2" alt="Strict Mypy Typing">
  </a>
  <a href="https://github.com/jamie-fernandez/bushwhacker/blob/main/LICENSE">
    <img src="https://img.shields.io/github/license/jamie-fernandez/bushwhacker?color=blue" alt="MIT License">
  </a>
</p>

<p>
  <a href="https://jamie-fernandez.github.io/bushwhacker/"><strong>📖 Documentation</strong></a>
  ·
  <a href="https://jamie-fernandez.github.io/bushwhacker/dev/reference/api/"><strong>📚 API Reference</strong></a>
  ·
  <a href="https://github.com/jamie-fernandez/bushwhacker/issues"><strong>🐛 Report a Bug</strong></a>
  ·
  <a href="https://github.com/jamie-fernandez/bushwhacker/blob/main/CONTRIBUTING.md"><strong>🤝 Contributing</strong></a>
</p>

</div>

---

## ✨ Why Bushwhacker?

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

### ✅ After: One fluent `Bushwhacker` pipeline

```python
from bushwhacker import BQ, Bushwhacker

flagged = (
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

---

## 🚀 Key Highlights

- 🪶 **Zero runtime dependencies:** Pure Python 3.10+ standard library—drop it into Django, Flask, FastAPI, or AWS Lambda with zero bloat.
- ⚡ **Lazy & short-circuiting:** Every chain step returns an immutable, reusable `Bushwhacker` backed by generators. `.first()`, `.exists()`, and `.take(n)` stop the moment they have enough items.
- 🛡️ **Dirty-data resilient:** Missing keys, `None` values, mixed types (like `"unknown"` in a numeric field), and cyclic references never crash lookups or sorting.
- 🔍 **Django-style `__` lookups & `BQ`:** Expressive filtering with `amount__gte=1000`, `name__icontains="acme"`, and composable `(BQ(...) | BQ(...)) & ~BQ(...)` expressions—named `BQ` so it never clashes with Django's `Q`.
- 🧬 **Strictly typed (`py.typed`):** Ships full PEP 561 type annotations verified with `mypy --strict`.

---

## ⚖️ How Bushwhacker Compares

| Capability | 🌿 Bushwhacker | Raw Python Loops | JSONPath / JMESPath | Pandas |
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
uv add bushwhacker
```

Or with `pip`:

```bash
pip install bushwhacker
```

---

## 🧭 Feature Tour

| Area | Highlights |
| :--- | :--- |
| **📥 Entry Points** | `Bushwhacker(data)`, `.from_json(raw)`, `.from_file(path)`, `.from_iter(items)` |
| **🌲 Deep Traversal** | `.at(*keys)`, `.find(key)`, `.find_where(...)`, `.walk()`, `.each()`, `.flatten()` |
| **🔎 Filtering & `BQ`** | `.where()`, `.exclude()`, 25+ `__` operators (`gte`, `between`, `icontains`, `regex`, `exists`, `isnull`, `has_all`, `len_gt`, …), and `BQ` boolean logic |
| **✂️ Reshaping** | `.pluck()`, `.select()`, `.omit()`, `.map()`, `.flat_map()`, `.unique()`, `.compact()`, `.sort_by()`, `.take()`, `.skip()`, `.slice()` |
| **📊 Terminals** | `.all()`, `.first()`, `.last()`, `.one()`, `.count()`, `.exists()`, `.group_by()`, `.index_by()`, `.sum()`, `.avg()`, `.min()`, `.max()`, `.stats()` |

👉 **Explore the full guides and API reference in the [Documentation](https://jamie-fernandez.github.io/bushwhacker/).**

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

See [CONTRIBUTING.md](CONTRIBUTING.md) for pull request guidelines and [SECURITY.md](SECURITY.md) for reporting vulnerabilities.

## 📄 License

Distributed under the [MIT License](LICENSE).
