# Bushwhacker

**Bushwhacker** is a zero-dependency, fluent Python query library for navigating, filtering, reshaping, and aggregating large nested dictionaries and JSON payloads—without string-based query languages (like JSONPath) or heavyweight dependencies (like Pandas).

## Why Bushwhacker?

- **Zero runtime dependencies** — pure Python 3.10+ stdlib, easy to drop into Django, Flask, or FastAPI services.
- **Fluent, chainable API** — inspired by `pydash` and Django QuerySets, with no brittle query strings.
- **Lazy & reusable pipelines** — every chain step returns an immutable `Bushwhacker` query backed by generators; `.first()`, `.exists()`, and `.take()` short-circuit immediately on large payloads.
- **Dirty-data resilient** — missing keys, `None` values, and mixed types never crash comparisons or sorting; cyclic structures are handled safely.

## Installation

```bash
uv add bushwhacker
# or
pip install bushwhacker
```

## Quick Start

```python
from bushwhacker import BQ, Bushwhacker

flagged_invoices = (
    Bushwhacker(payload)
    .find("accounts")
    .each()
    .where(tier="enterprise")
    .at("invoices")
    .each()
    .where(BQ(status="overdue") | BQ(status="disputed"), amount__gte=1000)
    .sort_by("amount", reverse=True)
    .select("id", "status", "amount", "currency")
    .all()
)
```

## Core Features

### Entry Points
- `Bushwhacker(data)` — wrap any Python `dict`, `list`, or nested structure
- `Bushwhacker.from_json(raw)` — parse a JSON string or bytes
- `Bushwhacker.from_file(path)` — load a JSON file from disk
- `Bushwhacker.from_iter(items)` — start a stream directly from a sequence or iterable of records

### Navigation & Deep Traversal
- `.at(*keys, default=...)` / `.get(*keys, default=...)` — traverse dict keys and list indices
- `.find(key, max_depth=None)` — recursively find all values for `key` at any depth
- `.find_where(*predicates, max_depth=None, **lookups)` — recursively find any node matching criteria
- `.walk(max_depth=None)` — lazily yield `(path_tuple, value)` pairs for every node
- `.each()`, `.keys()`, `.values()`, `.entries()`, `.flatten(depth=1)`

### Filtering & `BQ` Expressions
- `.where(*predicates, **lookups)` / `.exclude(*predicates, **lookups)`
- Django-style nested lookups with `__`:
  - Comparisons: `eq`, `ne`, `gt`, `gte`, `lt`, `lte`, `between`
  - Membership: `in`, `not_in`
  - Strings: `iexact`, `contains`, `icontains`, `startswith`, `istartswith`, `endswith`, `iendswith`, `regex`, `iregex`
  - Existence & Types: `exists`, `isnull`, `isinstance`
  - Collections: `has`, `has_any`, `has_all`, `len`, `len_gt`, `len_gte`, `len_lt`, `len_lte`, `empty`
  - Direct item operators: `.where(__gte=10)`
- Boolean composition with `BQ`: `(BQ(a=1) | BQ(b__gt=2)) & ~BQ(c="x")`

### Projection, Reshaping & Terminal Methods
- `.pluck(field)`, `.select(*fields, **renames)`, `.omit(*fields)`, `.map(fn)`, `.flat_map(fn)`, `.tap(fn)`
- `.unique(key=None)`, `.compact()`, `.sort_by(key, reverse=False)`, `.take(n)`, `.skip(n)`, `.slice(...)`
- Terminal methods: `.all()`, `.first()`, `.last()`, `.one()`, `.count()`, `.exists()`, `.group_by(key)`, `.index_by(key)`, `.sum(field)`, `.avg(field)`, `.min(field)`, `.max(field)`, `.stats(field)`

## Development

```bash
uv sync
uv run pytest
uv run ruff check .
uv run mypy src
```
