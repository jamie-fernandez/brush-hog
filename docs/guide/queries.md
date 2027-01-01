# 🌲 Queries & Pipelines

Every `Bushwhacker` query is **immutable** and **lazy**. Calling a chainable method returns a new query without mutating or exhausting the original one, so you can safely branch and reuse base queries.

!!! note "Lazy short-circuiting"
    Terminal methods like `.first()`, `.exists()`, and `.take(n)` pull only as many items from the underlying generator as needed—ideal for large JSON payloads.

## 📥 Entry Points

- `Bushwhacker(data)` — wrap any Python `dict`, `list`, or nested structure.
- `Bushwhacker.from_json(raw)` — parse a JSON string or `bytes`.
- `Bushwhacker.from_file(path)` — load a JSON file from disk.
- `Bushwhacker.from_iter(items)` — start a stream from any iterable of records.

## 🧭 Navigation & Deep Traversal

- `.at(*keys, default=...)` / `.get(*keys, default=...)` — traverse dict keys and list indices.
- `.find(key, max_depth=None)` — recursively find all values matching `key` at any depth.
- `.find_where(*predicates, max_depth=None, **lookups)` — recursively find any node matching criteria.
- `.walk(max_depth=None)` — lazily yield `(path_tuple, value)` pairs for every node (cycle-safe).
- `.each()`, `.keys()`, `.values()`, `.entries()`, `.flatten(depth=1)`.

## ✂️ Projection & Reshaping

- `.pluck(field)` — extract a single field or nested `a__b` path from each item.
- `.select(*fields, **renames)` — build dicts containing only selected or renamed fields.
- `.omit(*fields)` — drop keys from dict items.
- `.map(fn)`, `.flat_map(fn)`, `.tap(fn)` — transform or inspect items lazily.
- `.unique(key=None)`, `.compact()`, `.sort_by(key, reverse=False)`, `.take(n)`, `.skip(n)`, `.slice(...)`.

## 📊 Terminal Methods

Terminal methods execute the lazy pipeline:

- **Retrieval:** `.all()`, `.first(default=None)`, `.last(default=None)`, `.one()`
- **Inspection:** `.count()`, `.exists()`, `bool(query)`
- **Grouping:** `.group_by(key)`, `.index_by(key)`
- **Aggregation:** `.sum(field=None)`, `.avg(field=None)`, `.min(field=None, default=None)`, `.max(field=None, default=None)`, `.stats(field=None)`
