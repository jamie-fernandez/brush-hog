"""Cycle-safe lazy traversal utilities for nested Python data structures."""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator, Mapping
from typing import Any

from bushwhacker.lookups import Predicate


def iter_find_key(
    node: Any,
    key: str,
    *,
    max_depth: int | None = None,
) -> Iterator[Any]:
    """Lazily yield all values associated with `key` at any depth within `node`.

    Safe against cyclic references in Python containers.
    """
    seen: set[int] = set()

    def _walk(current: Any, depth: int) -> Iterator[Any]:
        if max_depth is not None and depth > max_depth:
            return
        if isinstance(current, Mapping):
            obj_id = id(current)
            if obj_id in seen:
                return
            seen.add(obj_id)
            try:
                for k, v in current.items():
                    if k == key:
                        yield v
                    yield from _walk(v, depth + 1)
            finally:
                seen.remove(obj_id)
        elif isinstance(current, (list, tuple)):
            obj_id = id(current)
            if obj_id in seen:
                return
            seen.add(obj_id)
            try:
                for elem in current:
                    yield from _walk(elem, depth + 1)
            finally:
                seen.remove(obj_id)

    yield from _walk(node, 0)


def iter_find_nodes(
    node: Any,
    predicate: Predicate,
    *,
    max_depth: int | None = None,
) -> Iterator[Any]:
    """Lazily yield every node at any depth within `node` that satisfies `predicate`."""
    seen: set[int] = set()

    def _walk(current: Any, depth: int) -> Iterator[Any]:
        if max_depth is not None and depth > max_depth:
            return

        if isinstance(current, Mapping):
            obj_id = id(current)
            if obj_id in seen:
                return
            if predicate(current):
                yield current
            seen.add(obj_id)
            try:
                for v in current.values():
                    yield from _walk(v, depth + 1)
            finally:
                seen.remove(obj_id)
        elif isinstance(current, (list, tuple)):
            obj_id = id(current)
            if obj_id in seen:
                return
            if predicate(current):
                yield current
            seen.add(obj_id)
            try:
                for elem in current:
                    yield from _walk(elem, depth + 1)
            finally:
                seen.remove(obj_id)
        else:
            if predicate(current):
                yield current

    yield from _walk(node, 0)


def iter_walk(
    node: Any,
    *,
    max_depth: int | None = None,
) -> Iterator[tuple[tuple[str | int, ...], Any]]:
    """Lazily yield `(path_tuple, value)` pairs for every node in `node`."""
    seen: set[int] = set()

    def _walk(
        current: Any, path: tuple[str | int, ...], depth: int
    ) -> Iterator[tuple[tuple[str | int, ...], Any]]:
        if max_depth is not None and depth > max_depth:
            return

        if isinstance(current, Mapping):
            obj_id = id(current)
            if obj_id in seen:
                return
            yield (path, current)
            seen.add(obj_id)
            try:
                for k, v in current.items():
                    key_seg: str | int = k if isinstance(k, (str, int)) else str(k)
                    yield from _walk(v, (*path, key_seg), depth + 1)
            finally:
                seen.remove(obj_id)
        elif isinstance(current, (list, tuple)):
            obj_id = id(current)
            if obj_id in seen:
                return
            yield (path, current)
            seen.add(obj_id)
            try:
                for idx, elem in enumerate(current):
                    yield from _walk(elem, (*path, idx), depth + 1)
            finally:
                seen.remove(obj_id)
        else:
            yield (path, current)

    yield from _walk(node, (), 0)


def iter_flatten(items: Iterable[Any], *, depth: int | None = 1) -> Iterator[Any]:
    """Lazily flatten nested lists/tuples up to `depth` levels (`None` for full flatten)."""
    seen: set[int] = set()

    def _flatten(elem: Any, remaining: int | None) -> Iterator[Any]:
        if isinstance(elem, (list, tuple)) and (remaining is None or remaining > 0):
            obj_id = id(elem)
            if obj_id in seen:
                return
            seen.add(obj_id)
            next_remaining = None if remaining is None else remaining - 1
            try:
                for child in elem:
                    yield from _flatten(child, next_remaining)
            finally:
                seen.remove(obj_id)
        else:
            yield elem

    for item in items:
        yield from _flatten(item, depth)


def dedupe_key(value: Any) -> Any:
    """Produce a hashable deduplication key for any Python/JSON value."""
    try:
        hash(value)
        return ("hashable", type(value), value)
    except TypeError:
        try:
            serialized = json.dumps(value, sort_keys=True, default=repr)
            return ("json", serialized)
        except TypeError:
            return ("repr", repr(value))
