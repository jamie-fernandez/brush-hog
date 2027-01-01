---
description: Navigate nested Python dicts and JSON trees safely at any depth with at, find, find_where, walk, each, and flatten.
---

# 🌲 Traversal

Navigate fixed paths, search arbitrarily nested trees, and iterate safely over ragged JSON structures.

## Fixed paths with `.at()` and `.get()`

Traverse dictionary keys and list indices in one step without risking `KeyError` or `IndexError`:

```python
from treebranch import TreeBranch

data = {"users": [{"profile": {"city": "Austin"}}, {"profile": {}}]}

first_city = TreeBranch(data).at("users", 0, "profile", "city").first()
# "Austin"

missing = TreeBranch(data).get("users", 1, "profile", "city", default="N/A").first()
# "N/A"
```

## Recursive key search with `.find()`

Find every value for a given key at **any depth**—no recursive helper functions needed:

```python
from treebranch import TreeBranch

data = {
    "user": {"name": "Alice", "id": 1},
    "friends": [{"user": {"name": "Bob", "id": 2}}],
}

names = TreeBranch(data).find("name").all()
# ["Alice", "Bob"]
```

Limit recursion depth with `max_depth`:

```python
top_level_only = TreeBranch(data).find("name", max_depth=2).all()
# ["Alice"]
```

## Recursive predicate search with `.find_where()`

Find any nested dict or node matching lookup criteria at any depth:

```python
from treebranch import TreeBranch

payload = {
    "regions": [
        {
            "sites": [
                {"code": "NA-1", "type": "office"},
                {"code": "NA-2", "type": "warehouse", "capacity": 1200},
            ]
        },
        {"sites": [{"code": "EU-1", "type": "warehouse", "capacity": 950}]},
    ]
}

large_warehouses = (
    TreeBranch(payload).find_where(type="warehouse", capacity__gte=900).pluck("code").all()
)
# ["NA-2", "EU-1"]
```

## Walking `(path, value)` pairs with `.walk()`

Inspect every node and its exact path tuple lazily:

```python
from treebranch import TreeBranch

data = {"a": {"b": [10, 20]}, "c": 20}

paths_to_20 = (
    TreeBranch(data).walk().where(lambda pair: pair[1] == 20).map(lambda pair: pair[0]).all()
)
# [("a", "b", 1), ("c",)]
```

## Expanding collections (`.each()`, `.flatten()`, `.entries()`)

```python
from treebranch import TreeBranch

nested = [[1, 2], [3, [4, 5]]]
TreeBranch(nested).each().flatten(depth=1).all()
# [1, 2, 3, [4, 5]]

obj = {"a": 1, "b": None, "c": 3}
TreeBranch(obj).entries().where(lambda kv: kv[1] is not None).map(lambda kv: kv[0]).all()
# ["a", "c"]
```

!!! note "Cycle safety"
    `.find()`, `.find_where()`, and `.walk()` track visited container object IDs so self-referencing dicts or lists never raise `RecursionError`.
