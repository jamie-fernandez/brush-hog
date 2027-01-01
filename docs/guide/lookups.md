# 🔎 Lookups & `BQ` Expressions

Filter streams with `.where(*predicates, **lookups)` and `.exclude(*predicates, **lookups)`.

## 🧩 Lookup Operators

Separate nested dictionary keys and list indices with double underscores (`__`), followed by an optional operator:

| Category | Operators |
| :--- | :--- |
| **🔢 Comparison** | `eq` (default), `ne`, `gt`, `gte`, `lt`, `lte`, `between` |
| **📋 Membership** | `in`, `not_in` |
| **🔤 String** | `iexact`, `contains`, `icontains`, `startswith`, `istartswith`, `endswith`, `iendswith`, `regex`, `iregex` |
| **❓ Existence & Types** | `exists`, `isnull`, `isinstance` |
| **📦 Collections** | `has`, `has_any`, `has_all`, `len`, `len_gt`, `len_gte`, `len_lt`, `len_lte`, `empty` |

Use a leading double underscore to match the current item directly:

```python
Bushwhacker.from_iter([1, 5, 10, 20]).where(__gte=10).all()
# [10, 20]
```

!!! tip "Dirty-data resilience"
    Type mismatches (such as comparing `"unknown" >= 10`) or missing nested keys evaluate cleanly to `False` instead of raising `TypeError` or `KeyError`.

## 🔗 Boolean Composition with `BQ`

Combine conditions with `&` (AND), `|` (OR), and `~` (NOT) using `BQ` (named `BQ` so it never clashes with Django's `Q`):

```python
from bushwhacker import BQ, Bushwhacker

expr = (BQ(status="pending") | BQ(meta__tier__gte=3)) & ~BQ(name__icontains="test")
matches = Bushwhacker.from_iter(records).where(expr).all()
```
