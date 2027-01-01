# Bushwhacker

**Bushwhacker** is a zero-dependency, fluent Python 3.10+ query library for navigating, filtering, reshaping, and aggregating large nested dictionaries and JSON payloads—without string-based query languages or heavyweight dependencies.

## Key Features

- **Zero runtime dependencies:** Pure Python 3.10+ standard library, ready for Django, Flask, or FastAPI services.
- **Fluent, chainable API:** Build readable pipelines without brittle query strings.
- **Lazy and reusable:** Every chain step returns an immutable `Bushwhacker` query backed by generators. Terminal methods like `.first()`, `.exists()`, and `.take()` short-circuit immediately.
- **Dirty-data resilient:** Missing keys, `None` values, mixed types, and cyclic references never crash queries or sorting.

## Installation

```bash
uv add bushwhacker
```

Or with `pip`:

```bash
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

## Next Steps

- Read [Queries & Pipelines](guide/queries.md) for entry points, traversal, reshaping, and aggregations.
- Read [Lookups & BQ Expressions](guide/lookups.md) for all Django-style `__` operators and boolean composition.
- Browse the [API Reference](reference/api.md) for full method signatures and types.
