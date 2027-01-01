---
title: Python Nested JSON Cookbook — Alternatives to JSONPath & Pandas
description: Copy-paste Python recipes to extract keys at arbitrary depth, flatten nested JSON without Pandas, sort dicts with None, and deduplicate unhashable dicts.
---

# 🍳 Cookbook

Common nested-JSON problems people reach for recursive functions, JSONPath, or Pandas to solve—handled in a few lines of zero-dependency Python.

## 1. Extract a key at arbitrary depth (no custom recursion)

**Instead of** writing a recursive `extract_keys(obj, target_key)` generator:

```python
from treebranch import TreeBranch

data = {
    "user": {"name": "Alice", "id": 1},
    "friends": [{"user": {"name": "Bob", "id": 2}}],
}

names = TreeBranch(data).find("name").all()
# ["Alice", "Bob"]
```

## 2. Replace JSONPath filter expressions

**Instead of** parsing brittle strings like `$.store.books[?(@.price > 15)].title`:

```python
from treebranch import TreeBranch

data = {
    "store": {
        "books": [
            {"title": "Python 101", "price": 10},
            {"title": "Advanced Python", "price": 25},
        ]
    }
}

expensive_titles = (
    TreeBranch(data).at("store", "books").each().where(price__gt=15).pluck("title").all()
)
# ["Advanced Python"]
```

## 3. Flatten nested dicts into clean records (without Pandas `json_normalize`)

**Instead of** installing Pandas just to flatten nested API responses into flat dicts:

```python
from treebranch import TreeBranch

data = [
    {"id": 1, "info": {"name": "Alice", "location": {"city": "New York"}}},
    {"id": 2, "info": {"name": "Bob", "location": {"city": "Chicago"}}},
]

flat = TreeBranch.from_iter(data).select("id", name="info__name", city="info__location__city").all()
# [
#     {"id": 1, "name": "Alice", "city": "New York"},
#     {"id": 2, "name": "Bob", "city": "Chicago"},
# ]
```

## 4. Sort nested dicts when some values are `None` or missing

**Instead of** crashing with `TypeError: '<' not supported between instances of 'NoneType' and 'int'`:

```python
from treebranch import TreeBranch

rows = [
    {"id": 1, "metrics": {"latency_ms": 120}},
    {"id": 2, "metrics": {"latency_ms": None}},
    {"id": 3, "metrics": {}},
    {"id": 4, "metrics": {"latency_ms": 45}},
]

ordered_ids = TreeBranch.from_iter(rows).sort_by("metrics__latency_ms").pluck("id").all()
# [4, 1, 2, 3]  # None and missing keys sort cleanly to the end
```

## 5. Deduplicate a list of dicts without `TypeError: unhashable type: 'dict'`

```python
from treebranch import TreeBranch

events = [
    {"event": "click", "meta": {"page": "/home"}},
    {"event": "click", "meta": {"page": "/home"}},
    {"event": "signup", "meta": {"page": "/pricing"}},
]

unique_events = TreeBranch.from_iter(events).unique().all()
# [{"event": "click", "meta": {"page": "/home"}}, {"event": "signup", "meta": {"page": "/pricing"}}]
```

## 6. Stop early on huge streams (lazy short-circuiting)

When scanning thousands of records for the first match, `.first()` and `.exists()` stop pulling from the generator immediately:

```python
from treebranch import TreeBranch


def stream_records():
    for i in range(1_000_000):
        yield {"id": i, "even": i % 2 == 0}


first_match = (
    TreeBranch(None).flat_map(lambda _: stream_records()).where(even=True, id__gte=10).first()
)
# {"id": 10, "even": True}  # only pulled 11 items, not 1,000,000
```
