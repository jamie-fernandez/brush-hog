# 📥 Inputs

`TreeChain` provides four entry points depending on how your data arrives.

## Wrapping a Python `dict` or `list`

Pass any nested Python object directly to `TreeChain(data)`:

```python
from treechain import TreeChain

payload = {"service": "billing", "events": [{"code": 200}, {"code": 500}]}

service_name = TreeChain(payload).at("service").one()
# "billing"
```

## Parsing a JSON string or bytes (`from_json`)

Use `TreeChain.from_json(raw)` for raw HTTP response bodies, webhook payloads, or queue messages:

```python
from treechain import TreeChain

raw = '{"service": "billing", "events": [{"code": 200}, {"code": 500}]}'

error_code = TreeChain.from_json(raw).at("events").each().where(code__gte=500).pluck("code").first()
# 500
```

## Loading a JSON file from disk (`from_file`)

Use `TreeChain.from_file(path)` with either a `str` or `pathlib.Path`:

```python
from pathlib import Path
from treechain import TQ, TreeChain

flagged = (
    TreeChain.from_file(Path("examples/invoices.json"))
    .find("accounts")
    .each()
    .where(tier="enterprise")
    .at("invoices")
    .each()
    .where(TQ(status="overdue") | TQ(status="disputed"), amount__gte=1000)
    .all()
)
```

## Starting directly from a list or iterable (`from_iter`)

When you already have a sequence of records (such as rows from an API pagination loop), `TreeChain.from_iter(items)` skips needing an initial `.each()` call:

```python
from treechain import TreeChain

records = [
    {"id": 1, "name": "Alice", "active": True},
    {"id": 2, "name": "Bob", "active": False},
    {"id": 3, "name": "Cara", "active": True},
]

active_names = TreeChain.from_iter(records).where(active=True).pluck("name").all()
# ["Alice", "Cara"]
```

!!! tip "Difference between `TreeChain(items)` and `TreeChain.from_iter(items)`"
    `TreeChain(items)` treats `items` as a **single** root value (call `.each()` to iterate over it). `TreeChain.from_iter(items)` immediately starts a stream of the elements inside `items`.
