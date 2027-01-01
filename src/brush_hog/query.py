"""Fluent, lazy query engine for nested Python dictionaries and JSON payloads."""

from __future__ import annotations

import itertools
import json
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from brush_hog.exceptions import MultipleResultsError, NotFoundError
from brush_hog.lookups import (
    MISSING,
    Predicate,
    build_predicate,
    parse_field_path,
    resolve_path,
)
from brush_hog.traversal import (
    dedupe_key,
    iter_find_key,
    iter_find_nodes,
    iter_flatten,
    iter_walk,
)

KeyExtractor = str | Sequence[str | int] | Callable[[Any], Any]
StreamFactory = Callable[[], Iterator[Any]]


def _make_extractor(key: KeyExtractor) -> Callable[[Any], Any]:
    """Turn a field path string, path tuple, or callable into a value extractor."""
    if callable(key):
        return key
    path = parse_field_path(key)
    return lambda item: resolve_path(item, path)


class BrushHog:
    """Fluent, immutable, lazy query pipeline for nested dicts and JSON structures.

    Every chaining method returns a new `BrushHog` instance without mutating the
    parent query or eagerly evaluating the data. Terminal methods (`.all()`,
    `.first()`, `.one()`, `.count()`, `.exists()`, etc.) execute the pipeline
    and short-circuit whenever possible.
    """

    __slots__ = ("_stream",)

    def __init__(self, data: Any, *, _stream: StreamFactory | None = None) -> None:
        if _stream is not None:
            self._stream: StreamFactory = _stream
        else:
            self._stream = lambda: iter((data,))

    # ------------------------------------------------------------------
    # Alternative constructors
    # ------------------------------------------------------------------

    @classmethod
    def from_json(cls, raw: str | bytes | bytearray) -> BrushHog:
        """Create a `BrushHog` query from a JSON string or bytes.

        Example:
            ```python
            from pathlib import Path
            from brush_hog import BrushHog

            raw = Path("examples/invoices.json").read_text(encoding="utf-8")
            BrushHog.from_json(raw).at("tenant").one()
            # 'acme-corp'
            ```
        """
        return cls(json.loads(raw))

    @classmethod
    def from_file(cls, path: str | Path, *, encoding: str = "utf-8") -> BrushHog:
        """Create a `BrushHog` query by loading a JSON file from disk.

        Example:
            ```python
            from brush_hog import BrushHog

            BrushHog.from_file("examples/invoices.json").at("tenant").one()
            # 'acme-corp'
            ```
        """
        with Path(path).open("r", encoding=encoding) as fh:
            return cls(json.load(fh))

    @classmethod
    def from_iter(cls, items: Iterable[Any]) -> BrushHog:
        """Create a `BrushHog` query whose initial stream yields each element of `items`.

        If `items` is a single-use iterator, it is materialized into a tuple so the
        resulting query remains safely reusable across multiple terminal calls.

        Example:
            ```python
            import json
            from pathlib import Path
            from brush_hog import BrushHog

            regions = json.loads(Path("examples/invoices.json").read_text())["regions"]
            BrushHog.from_iter(regions).pluck("name").all()
            # ['us-east', 'eu-central']
            ```
        """
        if isinstance(items, Sequence) and not isinstance(items, (str, bytes, bytearray)):
            return cls(None, _stream=lambda: iter(items))
        cached = tuple(items)
        return cls(None, _stream=lambda: iter(cached))

    def _chain(self, transform: Callable[[Iterator[Any]], Iterator[Any]]) -> BrushHog:
        parent_stream = self._stream
        return BrushHog(None, _stream=lambda: transform(parent_stream()))

    # ------------------------------------------------------------------
    # Navigation & traversal
    # ------------------------------------------------------------------

    def at(self, *keys: str | int, default: Any = MISSING) -> BrushHog:
        """Navigate down `keys` (dict keys or list indices) on each streamed item.

        Items where the path does not exist are dropped unless `default` is provided.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").at("regions", 0, "name").one()
            # 'us-east'
            ```
        """
        if not keys:
            return self

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                val = resolve_path(item, keys)
                if val is not MISSING:
                    yield val
                elif default is not MISSING:
                    yield default

        return self._chain(_gen)

    # Ergonomic alias for `.at()`
    get = at

    def find(self, key: str, *, max_depth: int | None = None) -> BrushHog:
        """Recursively find all values for `key` at any depth within each streamed item.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("currency").all()
            # ['USD', 'USD', 'USD', 'EUR']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield from iter_find_key(item, key, max_depth=max_depth)

        return self._chain(_gen)

    def find_where(
        self,
        *predicates: Predicate,
        max_depth: int | None = None,
        **lookups: Any,
    ) -> BrushHog:
        """Recursively walk each streamed item and yield every node matching the criteria.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find_where(status="disputed").pluck("id").all()
            # ['inv-4']
            ```
        """
        pred = build_predicate(predicates, lookups)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield from iter_find_nodes(item, pred, max_depth=max_depth)

        return self._chain(_gen)

    def walk(self, *, max_depth: int | None = None) -> BrushHog:
        """Recursively yield `(path_tuple, value)` pairs for every node in each item.

        Example:
            ```python
            (
                BrushHog.from_file("examples/invoices.json")
                .walk()
                .where(lambda pair: pair[1] == "EUR")
                .map(lambda pair: pair[0])
                .all()
            )
            # [('regions', 1, 'accounts', 0, 'invoices', 0, 'currency')]
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[tuple[tuple[str | int, ...], Any]]:
            for item in stream:
                yield from iter_walk(item, max_depth=max_depth)

        return self._chain(_gen)

    def each(self) -> BrushHog:
        """Expand `list`/`tuple` items into their individual elements.

        `None` items are skipped; non-sequence scalars/dicts are yielded as-is.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").at("regions").each().pluck("name").all()
            # ['us-east', 'eu-central']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if item is None:
                    continue
                if isinstance(item, (list, tuple)):
                    yield from item
                else:
                    yield item

        return self._chain(_gen)

    def keys(self) -> BrushHog:
        """Yield all keys from each `Mapping` item in the stream.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").keys().all()
            # ['tenant', 'regions']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield from item.keys()

        return self._chain(_gen)

    def values(self) -> BrushHog:
        """Yield all values from each `Mapping` item in the stream.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().first()
            # {'id': 'inv-1', 'status': 'overdue', 'amount': 4500.0, 'currency': 'USD'}
            BrushHog.from_file("examples/invoices.json").find("invoices").each().take(1).values().all()
            # ['inv-1', 'overdue', 4500.0, 'USD']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield from item.values()

        return self._chain(_gen)

    def entries(self) -> BrushHog:
        """Yield `(key, value)` pairs from each `Mapping` item in the stream.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().take(1).entries().all()
            # [('id', 'inv-1'), ('status', 'overdue'), ('amount', 4500.0), ('currency', 'USD')]
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[tuple[Any, Any]]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield from item.items()

        return self._chain(_gen)

    def flatten(self, depth: int | None = 1) -> BrushHog:
        """Lazily flatten nested lists/tuples up to `depth` levels (`None` for deep flatten).

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").flatten().pluck("id").all()
            # ['inv-1', 'inv-2', 'inv-3', 'inv-4']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            yield from iter_flatten(stream, depth=depth)

        return self._chain(_gen)

    # ------------------------------------------------------------------
    # Filtering, deduplication & slicing
    # ------------------------------------------------------------------

    def where(self, *predicates: Predicate, **lookups: Any) -> BrushHog:
        """Keep items matching all positional predicates/`BQ` objects and keyword lookups.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().where(status="overdue").pluck("id").all()
            # ['inv-1', 'inv-3']
            ```
        """
        pred = build_predicate(predicates, lookups)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if pred(item):
                    yield item

        return self._chain(_gen)

    def exclude(self, *predicates: Predicate, **lookups: Any) -> BrushHog:
        """Drop items matching the given predicates/`BQ` objects and keyword lookups.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().exclude(status="paid").pluck("id").all()
            # ['inv-1', 'inv-3', 'inv-4']
            ```
        """
        pred = build_predicate(predicates, lookups)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if not pred(item):
                    yield item

        return self._chain(_gen)

    def compact(self) -> BrushHog:
        """Drop `None` items from the stream.

        Example:
            ```python
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .map(lambda inv: inv["id"] if inv["status"] == "overdue" else None)
                .compact()
                .all()
            )
            # ['inv-1', 'inv-3']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if item is not None:
                    yield item

        return self._chain(_gen)

    def unique(self, key: KeyExtractor | None = None) -> BrushHog:
        """Lazily deduplicate items while preserving first-seen order.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("currency").unique().all()
            # ['USD', 'EUR']
            ```
        """
        extractor = _make_extractor(key) if key is not None else None

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            seen: set[Any] = set()
            for item in stream:
                raw_key = extractor(item) if extractor is not None else item
                k = dedupe_key(raw_key)
                if k not in seen:
                    seen.add(k)
                    yield item

        return self._chain(_gen)

    def take(self, n: int) -> BrushHog:
        """Yield at most the first `n` items.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().take(2).pluck("id").all()
            # ['inv-1', 'inv-2']
            ```
        """
        if n < 0:
            raise ValueError("take(n) requires n >= 0")

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            return itertools.islice(stream, n)

        return self._chain(_gen)

    limit = take

    def skip(self, n: int) -> BrushHog:
        """Skip the first `n` items.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().skip(2).pluck("id").all()
            # ['inv-3', 'inv-4']
            ```
        """
        if n < 0:
            raise ValueError("skip(n) requires n >= 0")

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            return itertools.islice(stream, n, None)

        return self._chain(_gen)

    offset = skip

    def slice(
        self,
        start: int | None,
        stop: int | None = None,
        step: int | None = None,
    ) -> BrushHog:
        """Lazily slice the stream using `itertools.islice` semantics.

        Example:
            ```python
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .slice(1, 3)
                .pluck("id")
                .all()
            )
            # ['inv-2', 'inv-3']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            if stop is None and step is None:
                return itertools.islice(stream, start)
            return itertools.islice(stream, start, stop, step)

        return self._chain(_gen)

    # ------------------------------------------------------------------
    # Projection, transformation & ordering
    # ------------------------------------------------------------------

    def pluck(self, field: str | Sequence[str | int], *, default: Any = MISSING) -> BrushHog:
        """Extract a single field (supports `__` nested paths) from each streamed item.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("accounts").each().pluck("id").all()
            # ['acc-1', 'acc-2', 'acc-3']
            ```
        """
        path = parse_field_path(field)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                val = resolve_path(item, path)
                if val is not MISSING:
                    yield val
                elif default is not MISSING:
                    yield default

        return self._chain(_gen)

    def select(self, *fields: str, default: Any = None, **renames: str) -> BrushHog:
        """Project each item into a dict containing only the requested/renamed fields.

        Supports `__` nested paths in both positional fields and keyword aliases.

        Example:
            ```python
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .take(2)
                .select("id", total="amount")
                .all()
            )
            # [{'id': 'inv-1', 'total': 4500.0}, {'id': 'inv-2', 'total': 1200.0}]
            ```
        """
        specs: list[tuple[str, tuple[str | int, ...]]] = [
            (field, parse_field_path(field)) for field in fields
        ]
        for alias, source in renames.items():
            specs.append((alias, parse_field_path(source)))

        def _gen(stream: Iterator[Any]) -> Iterator[dict[str, Any]]:
            for item in stream:
                projected: dict[str, Any] = {}
                for out_key, path in specs:
                    val = resolve_path(item, path)
                    projected[out_key] = default if val is MISSING else val
                yield projected

        return self._chain(_gen)

    def omit(self, *fields: str) -> BrushHog:
        """Return a shallow copy of each `Mapping` item without the specified top-level keys.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().omit("currency").first()
            # {'id': 'inv-1', 'status': 'overdue', 'amount': 4500.0}
            ```
        """
        drop = frozenset(fields)

        def _gen(stream: Iterator[Any]) -> Iterator[dict[Any, Any]]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield {k: v for k, v in item.items() if k not in drop}

        return self._chain(_gen)

    def map(self, fn: Callable[[Any], Any]) -> BrushHog:
        """Lazily transform each item with `fn`.

        Example:
            ```python
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .map(lambda inv: f"{inv['id']}:{inv['currency']}")
                .all()
            )
            # ['inv-1:USD', 'inv-2:USD', 'inv-3:USD', 'inv-4:EUR']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield fn(item)

        return self._chain(_gen)

    def flat_map(self, fn: Callable[[Any], Iterable[Any]]) -> BrushHog:
        """Lazily apply `fn` returning an iterable and flatten one level.

        Example:
            ```python
            (
                BrushHog.from_file("examples/invoices.json")
                .find("accounts")
                .each()
                .flat_map(lambda acc: acc["invoices"])
                .pluck("id")
                .all()
            )
            # ['inv-1', 'inv-2', 'inv-3', 'inv-4']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield from fn(item)

        return self._chain(_gen)

    def tap(self, fn: Callable[[Any], Any]) -> BrushHog:
        """Invoke `fn(item)` for side effects (e.g. logging) and yield `item` unchanged.

        Example:
            ```python
            seen = []
            BrushHog.from_file("examples/invoices.json").find("invoices").each().pluck("id").tap(seen.append).all()
            # seen == ['inv-1', 'inv-2', 'inv-3', 'inv-4']
            ```
        """

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                fn(item)
                yield item

        return self._chain(_gen)

    def sort_by(self, key: KeyExtractor, *, reverse: bool = False) -> BrushHog:
        """Sort items by a field path or callable; missing/`None` values are placed last.

        Example:
            ```python
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .sort_by("amount", reverse=True)
                .pluck("id")
                .all()
            )
            # ['inv-4', 'inv-1', 'inv-2', 'inv-3']
            ```
        """
        extractor = _make_extractor(key)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            present: list[tuple[Any, Any]] = []
            missing: list[Any] = []
            for item in stream:
                val = extractor(item)
                if val is MISSING or val is None:
                    missing.append(item)
                else:
                    present.append((val, item))
            present.sort(key=lambda pair: pair[0], reverse=reverse)
            for _, item in present:
                yield item
            yield from missing

        return self._chain(_gen)

    # ------------------------------------------------------------------
    # Terminal & aggregation methods
    # ------------------------------------------------------------------

    def __iter__(self) -> Iterator[Any]:
        return self._stream()

    def __bool__(self) -> bool:
        return self.exists()

    def all(self) -> list[Any]:
        """Materialize all matching items into a list.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().pluck("id").all()
            # ['inv-1', 'inv-2', 'inv-3', 'inv-4']
            ```
        """
        return list(self._stream())

    def first(self, default: Any = None) -> Any:
        """Return the first matching item, or `default` if empty (short-circuits).

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().pluck("id").first()
            # 'inv-1'
            ```
        """
        return next(self._stream(), default)

    def last(self, default: Any = None) -> Any:
        """Return the last matching item, or `default` if empty.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().pluck("id").last()
            # 'inv-4'
            ```
        """
        result = default
        for item in self._stream():
            result = item
        return result

    def one(self) -> Any:
        """Return the single matching item; raise if zero or multiple items match.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().where(status="disputed").pluck("id").one()
            # 'inv-4'
            ```
        """
        it = self._stream()
        try:
            first_item = next(it)
        except StopIteration:
            raise NotFoundError("Expected exactly one result, but found none.") from None
        try:
            next(it)
        except StopIteration:
            return first_item
        raise MultipleResultsError("Expected exactly one result, but found multiple.")

    def count(self) -> int:
        """Count the number of matching items.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().count()
            # 4
            ```
        """
        return sum(1 for _ in self._stream())

    def exists(self) -> bool:
        """Return `True` if at least one item matches (short-circuits on first match).

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().where(currency="EUR").exists()
            # True
            ```
        """
        return next(self._stream(), MISSING) is not MISSING

    def group_by(self, key: KeyExtractor, *, default: Any = None) -> dict[Any, list[Any]]:
        """Group matching items into a dict keyed by a field path or callable.

        Example:
            ```python
            grouped = (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .group_by("status")
            )
            {k: len(v) for k, v in grouped.items()}
            # {'overdue': 2, 'paid': 1, 'disputed': 1}
            ```
        """
        extractor = _make_extractor(key)
        groups: dict[Any, list[Any]] = defaultdict(list)
        for item in self._stream():
            k = extractor(item)
            groups[default if k is MISSING else k].append(item)
        return dict(groups)

    def index_by(self, key: KeyExtractor) -> dict[Any, Any]:
        """Index matching items into a dict keyed by a field path or callable.

        Items where the key is missing are skipped. Later items with the same key
        overwrite earlier ones.

        Example:
            ```python
            by_id = (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .index_by("id")
            )
            by_id["inv-4"]["amount"]
            # 8200.0
            ```
        """
        extractor = _make_extractor(key)
        indexed: dict[Any, Any] = {}
        for item in self._stream():
            k = extractor(item)
            if k is not MISSING:
                indexed[k] = item
        return indexed

    def _iter_values(self, field: KeyExtractor | None) -> Iterator[Any]:
        if field is None:
            for item in self._stream():
                if item is not None:
                    yield item
        else:
            extractor = _make_extractor(field)
            for item in self._stream():
                val = extractor(item)
                if val is not MISSING and val is not None:
                    yield val

    def sum(self, field: KeyExtractor | None = None) -> int | float:
        """Sum numeric items (or a numeric field across items), skipping `None`/missing.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().sum("amount")
            # 13999.0
            ```
        """
        total: int | float = 0
        for val in self._iter_values(field):
            total += val
        return total

    def avg(self, field: KeyExtractor | None = None) -> float | None:
        """Compute the arithmetic mean of items (or a field), or `None` if empty.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().avg("amount")
            # 3499.75
            ```
        """
        total: int | float = 0
        n = 0
        for val in self._iter_values(field):
            total += val
            n += 1
        return (total / n) if n > 0 else None

    def min(self, field: KeyExtractor | None = None, *, default: Any = None) -> Any:
        """Return the minimum value across items (or a field), or `default` if empty.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().min("amount")
            # 99.0
            ```
        """
        it = self._iter_values(field)
        try:
            current = next(it)
        except StopIteration:
            return default
        for val in it:
            if val < current:
                current = val
        return current

    def max(self, field: KeyExtractor | None = None, *, default: Any = None) -> Any:
        """Return the maximum value across items (or a field), or `default` if empty.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().max("amount")
            # 8200.0
            ```
        """
        it = self._iter_values(field)
        try:
            current = next(it)
        except StopIteration:
            return default
        for val in it:
            if val > current:
                current = val
        return current

    def stats(self, field: KeyExtractor | None = None) -> dict[str, Any]:
        """Compute `count`, `sum`, `avg`, `min`, and `max` in a single pass.

        Example:
            ```python
            BrushHog.from_file("examples/invoices.json").find("invoices").each().stats("amount")
            # {'count': 4, 'sum': 13999.0, 'avg': 3499.75, 'min': 99.0, 'max': 8200.0}
            ```
        """
        n = 0
        total: int | float = 0
        min_val: Any = None
        max_val: Any = None
        for val in self._iter_values(field):
            if n == 0:
                min_val = val
                max_val = val
            else:
                if val < min_val:
                    min_val = val
                if val > max_val:
                    max_val = val
            total += val
            n += 1
        return {
            "count": n,
            "sum": total,
            "avg": (total / n) if n > 0 else None,
            "min": min_val,
            "max": max_val,
        }
