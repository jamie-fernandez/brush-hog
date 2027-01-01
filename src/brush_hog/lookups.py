"""Django-style lookup evaluation and composable BQ boolean expressions."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping, Sequence, Sized
from typing import Any

from brush_hog.exceptions import InvalidLookupError

Predicate = Callable[[Any], bool]


class _MissingType:
    """Sentinel representing a missing key or index during path resolution."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "<MISSING>"


MISSING = _MissingType()


def resolve_path(item: Any, path: Sequence[str | int]) -> Any:
    """Traverse `item` along `path`, returning `MISSING` if any step fails."""
    current = item
    for segment in path:
        if isinstance(current, Mapping):
            if segment in current:
                current = current[segment]
            else:
                return MISSING
        elif isinstance(current, (list, tuple)):
            idx: int
            if isinstance(segment, int):
                idx = segment
            elif isinstance(segment, str) and (
                segment.isdigit() or (segment.startswith("-") and segment[1:].isdigit())
            ):
                idx = int(segment)
            else:
                return MISSING
            try:
                current = current[idx]
            except IndexError:
                return MISSING
        else:
            return MISSING
    return current


def parse_field_path(field: str | Sequence[str | int]) -> tuple[str | int, ...]:
    """Convert a `__`-delimited field string or sequence into a path tuple."""
    if isinstance(field, str):
        return tuple(field.split("__"))
    return tuple(field)


def _op_eq(val: Any, target: Any) -> bool:
    if val is MISSING:
        return False
    return bool(val == target)


def _op_ne(val: Any, target: Any) -> bool:
    if val is MISSING:
        return False
    return bool(val != target)


def _op_gt(val: Any, target: Any) -> bool:
    if val is MISSING or val is None:
        return False
    try:
        return bool(val > target)
    except TypeError:
        return False


def _op_gte(val: Any, target: Any) -> bool:
    if val is MISSING or val is None:
        return False
    try:
        return bool(val >= target)
    except TypeError:
        return False


def _op_lt(val: Any, target: Any) -> bool:
    if val is MISSING or val is None:
        return False
    try:
        return bool(val < target)
    except TypeError:
        return False


def _op_lte(val: Any, target: Any) -> bool:
    if val is MISSING or val is None:
        return False
    try:
        return bool(val <= target)
    except TypeError:
        return False


def _op_in(val: Any, target: Any) -> bool:
    if val is MISSING:
        return False
    try:
        return val in target
    except TypeError:
        return False


def _op_not_in(val: Any, target: Any) -> bool:
    if val is MISSING:
        return False
    try:
        return val not in target
    except TypeError:
        return False


def _op_between(val: Any, target: Any) -> bool:
    if val is MISSING or val is None:
        return False
    if not isinstance(target, (tuple, list)) or len(target) != 2:
        raise InvalidLookupError(
            "'between' lookup requires a 2-tuple or 2-element list (low, high)"
        )
    low, high = target
    try:
        return bool(low <= val <= high)
    except TypeError:
        return False


def _op_iexact(val: Any, target: Any) -> bool:
    if not isinstance(val, str) or not isinstance(target, str):
        return False
    return val.casefold() == target.casefold()


def _op_contains(val: Any, target: Any) -> bool:
    if val is MISSING or val is None:
        return False
    if isinstance(val, str):
        return isinstance(target, str) and target in val
    if isinstance(val, (list, tuple, set, frozenset, Mapping)):
        return target in val
    return False


def _op_icontains(val: Any, target: Any) -> bool:
    if not isinstance(val, str) or not isinstance(target, str):
        return False
    return target.casefold() in val.casefold()


def _op_startswith(val: Any, target: Any) -> bool:
    if not isinstance(val, str) or not isinstance(target, str):
        return False
    return val.startswith(target)


def _op_istartswith(val: Any, target: Any) -> bool:
    if not isinstance(val, str) or not isinstance(target, str):
        return False
    return val.casefold().startswith(target.casefold())


def _op_endswith(val: Any, target: Any) -> bool:
    if not isinstance(val, str) or not isinstance(target, str):
        return False
    return val.endswith(target)


def _op_iendswith(val: Any, target: Any) -> bool:
    if not isinstance(val, str) or not isinstance(target, str):
        return False
    return val.casefold().endswith(target.casefold())


def _op_regex(val: Any, target: Any) -> bool:
    if not isinstance(val, str):
        return False
    return re.search(target, val) is not None


def _op_iregex(val: Any, target: Any) -> bool:
    if not isinstance(val, str):
        return False
    if isinstance(target, re.Pattern):
        return re.search(target.pattern, val, re.IGNORECASE) is not None
    return re.search(target, val, re.IGNORECASE) is not None


def _op_isnull(val: Any, target: Any) -> bool:
    if val is MISSING:
        return False
    return (val is None) is bool(target)


def _op_exists(val: Any, target: Any) -> bool:
    return (val is not MISSING) is bool(target)


def _op_isinstance(val: Any, target: Any) -> bool:
    if val is MISSING:
        return False
    return isinstance(val, target)


def _op_has(val: Any, target: Any) -> bool:
    if isinstance(val, (list, tuple, set, frozenset, Mapping)):
        return target in val
    return False


def _op_has_any(val: Any, target: Any) -> bool:
    if not isinstance(val, (list, tuple, set, frozenset, Mapping)):
        return False
    if not isinstance(target, Iterable):
        raise InvalidLookupError("'has_any' lookup requires an iterable target")
    return any(elem in val for elem in target)


def _op_has_all(val: Any, target: Any) -> bool:
    if not isinstance(val, (list, tuple, set, frozenset, Mapping)):
        return False
    if not isinstance(target, Iterable):
        raise InvalidLookupError("'has_all' lookup requires an iterable target")
    return all(elem in val for elem in target)


def _op_len(val: Any, target: Any) -> bool:
    if not isinstance(val, Sized):
        return False
    return bool(len(val) == target)


def _op_len_gt(val: Any, target: Any) -> bool:
    if not isinstance(val, Sized):
        return False
    return bool(len(val) > target)


def _op_len_gte(val: Any, target: Any) -> bool:
    if not isinstance(val, Sized):
        return False
    return bool(len(val) >= target)


def _op_len_lt(val: Any, target: Any) -> bool:
    if not isinstance(val, Sized):
        return False
    return bool(len(val) < target)


def _op_len_lte(val: Any, target: Any) -> bool:
    if not isinstance(val, Sized):
        return False
    return bool(len(val) <= target)


def _op_empty(val: Any, target: Any) -> bool:
    if not isinstance(val, Sized):
        return False
    return (len(val) == 0) is bool(target)


OPERATORS: dict[str, Callable[[Any, Any], bool]] = {
    "eq": _op_eq,
    "ne": _op_ne,
    "gt": _op_gt,
    "gte": _op_gte,
    "lt": _op_lt,
    "lte": _op_lte,
    "in": _op_in,
    "not_in": _op_not_in,
    "between": _op_between,
    "iexact": _op_iexact,
    "contains": _op_contains,
    "icontains": _op_icontains,
    "startswith": _op_startswith,
    "istartswith": _op_istartswith,
    "endswith": _op_endswith,
    "iendswith": _op_iendswith,
    "regex": _op_regex,
    "iregex": _op_iregex,
    "isnull": _op_isnull,
    "exists": _op_exists,
    "isinstance": _op_isinstance,
    "has": _op_has,
    "has_any": _op_has_any,
    "has_all": _op_has_all,
    "len": _op_len,
    "len_gt": _op_len_gt,
    "len_gte": _op_len_gte,
    "len_lt": _op_len_lt,
    "len_lte": _op_len_lte,
    "empty": _op_empty,
}


def compile_lookup(key: str, target: Any) -> Predicate:
    """Compile a single keyword lookup (e.g. `user__age__gte=21` or `__gt=10`) to a predicate."""
    # Direct item operator: e.g. __gt=10 applies directly to the streamed item itself
    if key.startswith("__"):
        op_name = key[2:]
        if op_name in OPERATORS:
            op_fn = OPERATORS[op_name]
            return lambda item: op_fn(item, target)
        raise InvalidLookupError(f"Unknown direct lookup operator: '{op_name}'")

    parts = key.split("__")
    if len(parts) >= 2 and parts[-1] in OPERATORS:
        path = tuple(parts[:-1])
        op_fn = OPERATORS[parts[-1]]
    else:
        path = tuple(parts)
        op_fn = _op_eq

    # Validate eager structural constraints (e.g. `between` shape) at compile time
    if op_fn is _op_between and (not isinstance(target, (tuple, list)) or len(target) != 2):
        raise InvalidLookupError(
            "'between' lookup requires a 2-tuple or 2-element list (low, high)"
        )

    return lambda item: op_fn(resolve_path(item, path), target)


def build_predicate(predicates: tuple[Predicate, ...], lookups: dict[str, Any]) -> Predicate:
    """Combine positional callables/BQ objects and keyword lookups with logical AND."""
    compiled: list[Predicate] = list(predicates)
    for key, value in lookups.items():
        compiled.append(compile_lookup(key, value))

    if not compiled:
        return lambda _item: True
    if len(compiled) == 1:
        return compiled[0]

    checks = tuple(compiled)
    return lambda item: all(check(item) for check in checks)


class BQ:
    """Composable boolean query expression supporting `&` (AND), `|` (OR), and `~` (NOT).

    Example:
        ```python
        from brush_hog import BQ, BrushHog

        (
            BrushHog.from_file("examples/invoices.json")
            .find("invoices")
            .each()
            .where((BQ(status="overdue") | BQ(status="disputed")) & ~BQ(currency="EUR"))
            .pluck("id")
            .all()
        )
        # ['inv-1', 'inv-3']
        ```
    """

    __slots__ = ("_predicate",)

    def __init__(self, *predicates: Predicate, **lookups: Any) -> None:
        self._predicate: Predicate = build_predicate(predicates, lookups)

    def matches(self, item: Any) -> bool:
        """Evaluate whether `item` satisfies this query expression.

        Example:
            ```python
            from brush_hog import BQ, BrushHog

            inv = BrushHog.from_file("examples/invoices.json").find("invoices").each().first()
            (BQ(status="overdue") & BQ(amount__gte=1000)).matches(inv)
            # True
            ```
        """
        return self._predicate(item)

    def __call__(self, item: Any) -> bool:
        return self._predicate(item)

    def __and__(self, other: BQ | Predicate) -> BQ:
        left = self._predicate
        right = other._predicate if isinstance(other, BQ) else other
        return BQ(lambda item: left(item) and right(item))

    def __or__(self, other: BQ | Predicate) -> BQ:
        left = self._predicate
        right = other._predicate if isinstance(other, BQ) else other
        return BQ(lambda item: left(item) or right(item))

    def __invert__(self) -> BQ:
        inner = self._predicate
        return BQ(lambda item: not inner(item))
