# 🌲 Traversal

Navigate fixed paths, search arbitrarily nested trees, and iterate safely over ragged JSON structures.

## Fixed paths with `.at()` and `.get()`

Traverse dictionary keys and list indices in one step without risking `KeyError` or `IndexError`:

```python
from brush_hog import BrushHog

data = {"users": [{"profile": {"city": "Austin"}}, {"profile": {}}]}

first_city = BrushHog(data).at("users", 0, "profile", "city").first()
# "Austin"

missing = BrushHog(data).get("users", 1, "profile", "city", default="N/A").first()
# "N/A"
```

## Recursive key search with `.find()`

Find every value for a given key at **any depth**—no recursive helper functions needed:

```python
from brush_hog import BrushHog

data = {
    "user": {"name": "Alice", "id": 1},
    "friends": [{"user": {"name": "Bob", "id": 2}}],
}

names = BrushHog(data).find("name").all()
# ["Alice", "Bob"]
```

Limit recursion depth with `max_depth`:

```python
top_level_only = BrushHog(data).find("name", max_depth=2).all()
# ["Alice"]
```

## Recursive predicate search with `.find_where()`

Find any nested dict or node matching lookup criteria at any depth:

```python
from brush_hog import BrushHog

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
    BrushHog(payload).find_where(type="warehouse", capacity__gte=900).pluck("code").all()
)
# ["NA-2", "EU-1"]
```

## Walking `(path, value)` pairs with `.walk()`

Inspect every node and its exact path tuple lazily:

```python
from brush_hog import BrushHog

data = {"a": {"b": [10, 20]}, "c": 20}

paths_to_20 = (
    BrushHog(data).walk().where(lambda pair: pair[1] == 20).map(lambda pair: pair[0]).all()
)
# [("a", "b", 1), ("c",)]
```

## Expanding collections (`.each()`, `.flatten()`, `.entries()`)

```python
from brush_hog import BrushHog

nested = [[1, 2], [3, [4, 5]]]
BrushHog(nested).each().flatten(depth=1).all()
# [1, 2, 3, [4, 5]]

obj = {"a": 1, "b": None, "c": 3}
BrushHog(obj).entries().where(lambda kv: kv[1] is not None).map(lambda kv: kv[0]).all()
# ["a", "c"]
```

!!! note "Cycle safety"
    `.find()`, `.find_where()`, and `.walk()` track visited container object IDs so self-referencing dicts or lists never raise `RecursionError`.
