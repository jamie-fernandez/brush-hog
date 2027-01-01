---
hide:
  - navigation
---

# ✨ Features

**BrushHog** replaces brittle nested `for`/`if`/`try` loops and string-based JSONPath queries with readable, lazy, type-safe Python pipelines.

## 🪶 Zero Runtime Dependencies

BrushHog uses only the Python 3.10+ standard library. There are no C extensions, no transitive dependencies to audit, and minimal startup overhead.

## ⚡ Lazy & Immutable Pipelines

Every chainable method returns a new `BrushHog` instance backed by generators:

- **Safe branching:** Reuse a base query across multiple filters without exhausting or mutating it.
- **Short-circuiting:** `.first()`, `.exists()`, and `.take(n)` pull only as many items as required.

```python
from brush_hog import BrushHog

base = BrushHog(payload).at("orders").each()
paid_total = base.where(status="paid").sum("total")
refunded_count = base.where(status="refunded").count()
```

## 🛡️ Dirty-Data & Cycle Safety

Real-world API payloads contain missing keys, `None` values, mixed types (such as `"unknown"` in an integer field), and occasionally cyclic references:

- Missing keys and type mismatches in `.where()` evaluate cleanly to `False` instead of raising `KeyError` or `TypeError`.
- `.sort_by()` places `None` and incomparable values cleanly at the end instead of crashing.
- `.find()`, `.find_where()`, and `.walk()` track visited container IDs so cyclic dicts or lists never trigger `RecursionError`.

## 🔍 Expressive Lookups & `BQ` Logic

Filter nested fields with 25+ double-underscore (`__`) operators and combine arbitrary boolean logic using `&` (AND), `|` (OR), and `~` (NOT):

```python
from brush_hog import BQ, BrushHog

matches = (
    BrushHog.from_iter(records)
    .where(
        (BQ(status="overdue") | BQ(status="disputed")) & ~BQ(archived=True),
        amount__gte=1000,
    )
    .all()
)
```

## 🧬 Strict Static Typing (`py.typed`)

BrushHog ships a PEP 561 `py.typed` marker and passes `mypy --strict` across Python 3.10, 3.11, 3.12, and 3.13—giving you IDE autocomplete instead of opaque query strings.

## ⚖️ How BrushHog Compares

| Capability | 🌿 BrushHog | Raw Python Loops | JSONPath / JMESPath | Pandas |
| :--- | :---: | :---: | :---: | :---: |
| **Zero dependencies** | ✅ | ✅ | ❌ | ❌ |
| **No brittle query strings** | ✅ | ✅ | ❌ | ✅ |
| **Safe on missing keys / `None` / mixed types** | ✅ | ❌ (manual) | ⚠️ varies | ⚠️ NaN coercion |
| **Lazy & short-circuiting on large JSON** | ✅ | ⚠️ manual | ❌ | ❌ |
| **Cycle-safe recursive traversal** | ✅ | ❌ (manual) | ❌ | ❌ |
| **IDE autocomplete & `mypy --strict`** | ✅ | ✅ | ❌ | ⚠️ partial |
