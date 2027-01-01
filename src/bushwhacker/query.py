"""Fluent, lazy query engine for nested Python dictionaries and JSON payloads."""

from __future__ import annotations

import itertools
import json
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from bushwhacker.exceptions import MultipleResultsError, NotFoundError
from bushwhacker.lookups import (
    MISSING,
    Predicate,
    build_predicate,
    parse_field_path,
    resolve_path,
)
from bushwhacker.traversal import (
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


class Bushwhacker:
    """Fluent, immutable, lazy query pipeline for nested dicts and JSON structures.

    Every chaining method returns a new `Bushwhacker` instance without mutating the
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
    def from_json(cls, raw: str | bytes | bytearray) -> Bushwhacker:
        """Create a `Bushwhacker` query from a JSON string or bytes."""
        return cls(json.loads(raw))

    @classmethod
    def from_file(cls, path: str | Path, *, encoding: str = "utf-8") -> Bushwhacker:
        """Create a `Bushwhacker` query by loading a JSON file from disk."""
        with Path(path).open("r", encoding=encoding) as fh:
            return cls(json.load(fh))

    @classmethod
    def from_iter(cls, items: Iterable[Any]) -> Bushwhacker:
        """Create a `Bushwhacker` query whose initial stream yields each element of `items`.

        If `items` is a single-use iterator, it is materialized into a tuple so the
        resulting query remains safely reusable across multiple terminal calls.
        """
        if isinstance(items, Sequence) and not isinstance(items, (str, bytes, bytearray)):
            return cls(None, _stream=lambda: iter(items))
        cached = tuple(items)
        return cls(None, _stream=lambda: iter(cached))

    def _chain(self, transform: Callable[[Iterator[Any]], Iterator[Any]]) -> Bushwhacker:
        parent_stream = self._stream
        return Bushwhacker(None, _stream=lambda: transform(parent_stream()))

    # ------------------------------------------------------------------
    # Navigation & traversal
    # ------------------------------------------------------------------

    def at(self, *keys: str | int, default: Any = MISSING) -> Bushwhacker:
        """Navigate down `keys` (dict keys or list indices) on each streamed item.

        Items where the path does not exist are dropped unless `default` is provided.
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

    def find(self, key: str, *, max_depth: int | None = None) -> Bushwhacker:
        """Recursively find all values for `key` at any depth within each streamed item."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield from iter_find_key(item, key, max_depth=max_depth)

        return self._chain(_gen)

    def find_where(
        self,
        *predicates: Predicate,
        max_depth: int | None = None,
        **lookups: Any,
    ) -> Bushwhacker:
        """Recursively walk each streamed item and yield every node matching the criteria."""
        pred = build_predicate(predicates, lookups)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield from iter_find_nodes(item, pred, max_depth=max_depth)

        return self._chain(_gen)

    def walk(self, *, max_depth: int | None = None) -> Bushwhacker:
        """Recursively yield `(path_tuple, value)` pairs for every node in each item."""

        def _gen(stream: Iterator[Any]) -> Iterator[tuple[tuple[str | int, ...], Any]]:
            for item in stream:
                yield from iter_walk(item, max_depth=max_depth)

        return self._chain(_gen)

    def each(self) -> Bushwhacker:
        """Expand `list`/`tuple` items into their individual elements.

        `None` items are skipped; non-sequence scalars/dicts are yielded as-is.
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

    def keys(self) -> Bushwhacker:
        """Yield all keys from each `Mapping` item in the stream."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield from item.keys()

        return self._chain(_gen)

    def values(self) -> Bushwhacker:
        """Yield all values from each `Mapping` item in the stream."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield from item.values()

        return self._chain(_gen)

    def entries(self) -> Bushwhacker:
        """Yield `(key, value)` pairs from each `Mapping` item in the stream."""

        def _gen(stream: Iterator[Any]) -> Iterator[tuple[Any, Any]]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield from item.items()

        return self._chain(_gen)

    def flatten(self, depth: int | None = 1) -> Bushwhacker:
        """Lazily flatten nested lists/tuples up to `depth` levels (`None` for deep flatten)."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            yield from iter_flatten(stream, depth=depth)

        return self._chain(_gen)

    # ------------------------------------------------------------------
    # Filtering, deduplication & slicing
    # ------------------------------------------------------------------

    def where(self, *predicates: Predicate, **lookups: Any) -> Bushwhacker:
        """Keep items matching all positional predicates/`BQ` objects and keyword lookups."""
        pred = build_predicate(predicates, lookups)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if pred(item):
                    yield item

        return self._chain(_gen)

    def exclude(self, *predicates: Predicate, **lookups: Any) -> Bushwhacker:
        """Drop items matching the given predicates/`BQ` objects and keyword lookups."""
        pred = build_predicate(predicates, lookups)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if not pred(item):
                    yield item

        return self._chain(_gen)

    def compact(self) -> Bushwhacker:
        """Drop `None` items from the stream."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                if item is not None:
                    yield item

        return self._chain(_gen)

    def unique(self, key: KeyExtractor | None = None) -> Bushwhacker:
        """Lazily deduplicate items while preserving first-seen order."""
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

    def take(self, n: int) -> Bushwhacker:
        """Yield at most the first `n` items."""
        if n < 0:
            raise ValueError("take(n) requires n >= 0")

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            return itertools.islice(stream, n)

        return self._chain(_gen)

    limit = take

    def skip(self, n: int) -> Bushwhacker:
        """Skip the first `n` items."""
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
    ) -> Bushwhacker:
        """Lazily slice the stream using `itertools.islice` semantics."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            if stop is None and step is None:
                return itertools.islice(stream, start)
            return itertools.islice(stream, start, stop, step)

        return self._chain(_gen)

    # ------------------------------------------------------------------
    # Projection, transformation & ordering
    # ------------------------------------------------------------------

    def pluck(self, field: str | Sequence[str | int], *, default: Any = MISSING) -> Bushwhacker:
        """Extract a single field (supports `__` nested paths) from each streamed item."""
        path = parse_field_path(field)

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                val = resolve_path(item, path)
                if val is not MISSING:
                    yield val
                elif default is not MISSING:
                    yield default

        return self._chain(_gen)

    def select(self, *fields: str, default: Any = None, **renames: str) -> Bushwhacker:
        """Project each item into a dict containing only the requested/renamed fields.

        Supports `__` nested paths in both positional fields and keyword aliases:
        `.select("id", email="user__email", city="shipping__address__city")`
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

    def omit(self, *fields: str) -> Bushwhacker:
        """Return a shallow copy of each `Mapping` item without the specified top-level keys."""
        drop = frozenset(fields)

        def _gen(stream: Iterator[Any]) -> Iterator[dict[Any, Any]]:
            for item in stream:
                if isinstance(item, Mapping):
                    yield {k: v for k, v in item.items() if k not in drop}

        return self._chain(_gen)

    def map(self, fn: Callable[[Any], Any]) -> Bushwhacker:
        """Lazily transform each item with `fn`."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield fn(item)

        return self._chain(_gen)

    def flat_map(self, fn: Callable[[Any], Iterable[Any]]) -> Bushwhacker:
        """Lazily apply `fn` returning an iterable and flatten one level."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                yield from fn(item)

        return self._chain(_gen)

    def tap(self, fn: Callable[[Any], Any]) -> Bushwhacker:
        """Invoke `fn(item)` for side effects (e.g. logging) and yield `item` unchanged."""

        def _gen(stream: Iterator[Any]) -> Iterator[Any]:
            for item in stream:
                fn(item)
                yield item

        return self._chain(_gen)

    def sort_by(self, key: KeyExtractor, *, reverse: bool = False) -> Bushwhacker:
        """Sort items by a field path or callable; missing/`None` values are placed last."""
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
        """Materialize all matching items into a list."""
        return list(self._stream())

    def first(self, default: Any = None) -> Any:
        """Return the first matching item, or `default` if empty (short-circuits)."""
        return next(self._stream(), default)

    def last(self, default: Any = None) -> Any:
        """Return the last matching item, or `default` if empty."""
        result = default
        for item in self._stream():
            result = item
        return result

    def one(self) -> Any:
        """Return the single matching item; raise if zero or multiple items match."""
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
        """Count the number of matching items."""
        return sum(1 for _ in self._stream())

    def exists(self) -> bool:
        """Return `True` if at least one item matches (short-circuits on first match)."""
        return next(self._stream(), MISSING) is not MISSING

    def group_by(self, key: KeyExtractor, *, default: Any = None) -> dict[Any, list[Any]]:
        """Group matching items into a dict keyed by a field path or callable."""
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
        """Sum numeric items (or a numeric field across items), skipping `None`/missing."""
        total: int | float = 0
        for val in self._iter_values(field):
            total += val
        return total

    def avg(self, field: KeyExtractor | None = None) -> float | None:
        """Compute the arithmetic mean of items (or a field), or `None` if empty."""
        total: int | float = 0
        n = 0
        for val in self._iter_values(field):
            total += val
            n += 1
        return (total / n) if n > 0 else None

    def min(self, field: KeyExtractor | None = None, *, default: Any = None) -> Any:
        """Return the minimum value across items (or a field), or `default` if empty."""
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
        """Return the maximum value across items (or a field), or `default` if empty."""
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
        """Compute `count`, `sum`, `avg`, `min`, and `max` in a single pass."""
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
