---
description: Filter nested Python dictionaries with 25+ double-underscore lookup operators and composable TQ boolean expressions without KeyError or TypeError.
---

# 🔎 Filtering & Operators

Filter streams with `.where(*predicates, **lookups)` to keep matching items and `.exclude(*predicates, **lookups)` to drop them.

## 🧩 Lookup Operators

Separate nested dictionary keys and list indices with double underscores (`__`), followed by an optional operator:

| Category | Operators |
| :--- | :--- |
| **🔢 Comparison** | `eq` (default), `ne`, `gt`, `gte`, `lt`, `lte`, `between` |
| **📋 Membership** | `in`, `not_in` |
| **🔤 String** | `iexact`, `contains`, `icontains`, `startswith`, `istartswith`, `endswith`, `iendswith`, `regex`, `iregex` |
| **❓ Existence & Types** | `exists`, `isnull`, `isinstance` |
| **📦 Collections** | `has`, `has_any`, `has_all`, `len`, `len_gt`, `len_gte`, `len_lt`, `len_lte`, `empty` |

## Nested paths and list indices

```python
from treebranch import TreeBranch

records = [
    {"id": 1, "meta": {"region": "us-east", "tier": 3}, "orders": [{"sku": "A-100", "total": 250}]},
    {"id": 2, "meta": {"region": "eu-west", "tier": 1}, "orders": []},
]

matches = (
    TreeBranch.from_iter(records)
    .where(meta__region__startswith="us-", orders__0__sku="A-100")
    .pluck("id")
    .all()
)
# [1]
```

## Direct item operators

Use a leading double underscore (`__`) to filter primitive streams directly:

```python
from treebranch import TreeBranch

TreeBranch.from_iter([1, 5, 10, 15, 20]).where(__between=(5, 15)).all()
# [5, 10, 15]
```

## 🔗 Boolean Composition with `TQ`

Combine conditions with `&` (AND), `|` (OR), and `~` (NOT) using `TQ`, and freely mix `TQ` with plain callables and keyword lookups:

```python
from treebranch import TQ, TreeBranch

expr = (TQ(status="pending") | TQ(meta__tier__gte=3)) & ~TQ(name__icontains="test")
matches = TreeBranch.from_iter(records).where(expr, lambda r: len(r.get("orders", [])) >= 1).all()
```

!!! tip "Dirty-data resilience"
    Type mismatches (such as comparing `"unknown" >= 10`) or missing nested keys evaluate cleanly to `False` instead of raising `TypeError` or `KeyError`.
