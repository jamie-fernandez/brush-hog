---
description: Pluck nested fields, rename projected dicts, deduplicate unhashable dicts, and sort dirty JSON with None values safely in Python.
---

# ✂️ Reshaping

Extract, rename, deduplicate, sort, and slice streams cleanly without writing manual list comprehensions.

## Extracting & renaming fields (`.pluck()`, `.select()`, `.omit()`)

```python
from treebranch import TreeBranch

users = [
    {"id": 1, "secret": "x", "profile": {"name": "Ada", "age": 30}},
    {"id": 2, "secret": "y", "profile": {"name": "Ben", "age": 25}},
]

# Extract a single nested path
TreeBranch.from_iter(users).pluck("profile__name").all()
# ["Ada", "Ben"]

# Project flat dicts with renamed nested fields
TreeBranch.from_iter(users).select("id", name="profile__name", age="profile__age").all()
# [{"id": 1, "name": "Ada", "age": 30}, {"id": 2, "name": "Ben", "age": 25}]

# Drop sensitive keys
TreeBranch.from_iter(users).omit("secret").first()
# {"id": 1, "profile": {"name": "Ada", "age": 30}}
```

## Deduplicating unhashable dicts (`.unique()`)

Python's `set()` fails on dicts with `TypeError: unhashable type: 'dict'`. `.unique()` handles nested dicts cleanly, with an optional `key`:

```python
from treebranch import TreeBranch

items = [
    {"sku": "A", "meta": {"color": "red"}},
    {"sku": "B", "meta": {"color": "blue"}},
    {"sku": "A", "meta": {"color": "red"}},
    {"sku": "A", "meta": {"color": "green"}},
]

len(TreeBranch.from_iter(items).unique().all())
# 3

TreeBranch.from_iter(items).unique(key="sku").pluck("sku").all()
# ["A", "B"]
```

## Dirty-data-safe sorting (`.sort_by()`)

Missing keys and `None` values are automatically placed at the end instead of raising `TypeError`:

```python
from treebranch import TreeBranch

users = [
    {"id": 3, "profile": {"age": 30}},
    {"id": 1, "profile": {"age": None}},
    {"id": 2, "profile": {"age": 25}},
]

TreeBranch.from_iter(users).sort_by("profile__age").pluck("id").all()
# [2, 3, 1]
```

## Cleaning, transforming, and slicing

```python
from treebranch import TreeBranch

seen = []
result = (
    TreeBranch.from_iter([None, 10, 20, None, 30, 40, 50])
    .compact()  # drops None values
    .skip(1)  # skips 10
    .take(3)  # takes 20, 30, 40
    .tap(seen.append)  # side-effect inspection without breaking the chain
    .map(lambda x: x * 2)
    .all()
)
# result == [40, 60, 80], seen == [20, 30, 40]
```
