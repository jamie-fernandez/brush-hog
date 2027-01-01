# 📥 Inputs

`BrushHog` provides four entry points depending on how your data arrives.

## Wrapping a Python `dict` or `list`

Pass any nested Python object directly to `BrushHog(data)`:

```python
from brush_hog import BrushHog

payload = {"service": "billing", "events": [{"code": 200}, {"code": 500}]}

service_name = BrushHog(payload).at("service").one()
# "billing"
```

## Parsing a JSON string or bytes (`from_json`)

Use `BrushHog.from_json(raw)` for raw HTTP response bodies, webhook payloads, or queue messages:

```python
from brush_hog import BrushHog

raw = '{"service": "billing", "events": [{"code": 200}, {"code": 500}]}'

error_code = BrushHog.from_json(raw).at("events").each().where(code__gte=500).pluck("code").first()
# 500
```

## Loading a JSON file from disk (`from_file`)

Use `BrushHog.from_file(path)` with either a `str` or `pathlib.Path`:

```python
from pathlib import Path
from brush_hog import BQ, BrushHog

flagged = (
    BrushHog.from_file(Path("examples/invoices.json"))
    .find("accounts")
    .each()
    .where(tier="enterprise")
    .at("invoices")
    .each()
    .where(BQ(status="overdue") | BQ(status="disputed"), amount__gte=1000)
    .all()
)
```

## Starting directly from a list or iterable (`from_iter`)

When you already have a sequence of records (such as rows from an API pagination loop), `BrushHog.from_iter(items)` skips needing an initial `.each()` call:

```python
from brush_hog import BrushHog

records = [
    {"id": 1, "name": "Alice", "active": True},
    {"id": 2, "name": "Bob", "active": False},
    {"id": 3, "name": "Cara", "active": True},
]

active_names = BrushHog.from_iter(records).where(active=True).pluck("name").all()
# ["Alice", "Cara"]
```

!!! tip "Difference between `BrushHog(items)` and `BrushHog.from_iter(items)`"
    `BrushHog(items)` treats `items` as a **single** root value (call `.each()` to iterate over it). `BrushHog.from_iter(items)` immediately starts a stream of the elements inside `items`.
