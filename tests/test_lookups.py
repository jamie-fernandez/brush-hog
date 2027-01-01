"""Tests for Django-style lookups and composable BQ expressions."""

from __future__ import annotations

import re

import pytest

from bushwhacker import BQ, Bushwhacker, InvalidLookupError


@pytest.fixture
def records() -> list[dict[str, object]]:
    return [
        {
            "id": 1,
            "name": "Alice Smith",
            "status": "active",
            "age": 32,
            "score": 95.5,
            "tags": ["vip", "enterprise", "beta"],
            "meta": {"region": "us-east", "tier": 3, "note": None},
            "orders": [{"sku": "A-100", "total": 250}, {"sku": "B-200", "total": 50}],
        },
        {
            "id": 2,
            "name": "bob jones",
            "status": "pending",
            "age": 24,
            "score": None,
            "tags": ["starter"],
            "meta": {"region": "eu-west", "tier": 1},
            "orders": [],
        },
        {
            "id": 3,
            "name": "Charlie Brown",
            "status": "active",
            "age": 45,
            "score": 80.0,
            "tags": ["enterprise", "legacy"],
            "meta": {"region": "us-west", "tier": 2, "note": "VIP account"},
            "orders": [{"sku": "A-100", "total": 1200}],
        },
        {
            "id": 4,
            "name": "Diana Prince",
            "status": "archived",
            "age": "unknown",  # dirty enterprise data
            "score": 60.0,
            "tags": [],
            "meta": {},
        },
    ]


def test_comparison_operators(records: list[dict[str, object]]) -> None:
    q = Bushwhacker.from_iter(records)
    assert q.where(status="active").pluck("id").all() == [1, 3]
    assert q.where(status__eq="pending").pluck("id").all() == [2]
    assert q.where(status__ne="active").pluck("id").all() == [2, 4]
    assert q.where(age__gt=30).pluck("id").all() == [1, 3]
    assert q.where(age__gte=32).pluck("id").all() == [1, 3]
    assert q.where(age__lt=32).pluck("id").all() == [2]
    assert q.where(age__lte=32).pluck("id").all() == [1, 2]
    assert q.where(age__between=(24, 32)).pluck("id").all() == [1, 2]


def test_membership_operators(records: list[dict[str, object]]) -> None:
    q = Bushwhacker.from_iter(records)
    assert q.where(status__in=["active", "pending"]).pluck("id").all() == [1, 2, 3]
    assert q.where(status__not_in=["active", "pending"]).pluck("id").all() == [4]


def test_string_operators(records: list[dict[str, object]]) -> None:
    q = Bushwhacker.from_iter(records)
    assert q.where(name__iexact="BOB JONES").pluck("id").all() == [2]
    assert q.where(name__contains="Smith").pluck("id").all() == [1]
    assert q.where(name__icontains="brown").pluck("id").all() == [3]
    assert q.where(name__startswith="Alice").pluck("id").all() == [1]
    assert q.where(name__istartswith="bob").pluck("id").all() == [2]
    assert q.where(name__endswith="Prince").pluck("id").all() == [4]
    assert q.where(name__iendswith="JONES").pluck("id").all() == [2]
    assert q.where(name__regex=r"^Charlie\s+B").pluck("id").all() == [3]
    assert q.where(name__iregex=r"alice\s+smith").pluck("id").all() == [1]
    assert q.where(name__iregex=re.compile(r"diana")).pluck("id").all() == [4]


def test_null_exists_and_type_operators(records: list[dict[str, object]]) -> None:
    q = Bushwhacker.from_iter(records)
    assert q.where(score__isnull=True).pluck("id").all() == [2]
    assert q.where(score__isnull=False).pluck("id").all() == [1, 3, 4]
    assert q.where(meta__note__exists=True).pluck("id").all() == [1, 3]
    assert q.where(meta__note__exists=False).pluck("id").all() == [2, 4]
    assert q.where(meta__note__isnull=True).pluck("id").all() == [1]
    assert q.where(age__isinstance=int).pluck("id").all() == [1, 2, 3]
    assert q.where(age__isinstance=str).pluck("id").all() == [4]


def test_collection_and_length_operators(records: list[dict[str, object]]) -> None:
    q = Bushwhacker.from_iter(records)
    assert q.where(tags__has="enterprise").pluck("id").all() == [1, 3]
    assert q.where(tags__contains="vip").pluck("id").all() == [1]
    assert q.where(tags__has_any=["vip", "starter"]).pluck("id").all() == [1, 2]
    assert q.where(tags__has_all=["vip", "beta"]).pluck("id").all() == [1]
    assert q.where(tags__len=1).pluck("id").all() == [2]
    assert q.where(tags__len_gt=1).pluck("id").all() == [1, 3]
    assert q.where(tags__len_gte=2).pluck("id").all() == [1, 3]
    assert q.where(tags__len_lt=2).pluck("id").all() == [2, 4]
    assert q.where(tags__len_lte=1).pluck("id").all() == [2, 4]
    assert q.where(tags__empty=True).pluck("id").all() == [4]
    assert q.where(tags__empty=False).pluck("id").all() == [1, 2, 3]


def test_nested_paths_and_list_indices(records: list[dict[str, object]]) -> None:
    q = Bushwhacker.from_iter(records)
    assert q.where(meta__region__startswith="us-").pluck("id").all() == [1, 3]
    assert q.where(meta__tier__gte=2).pluck("id").all() == [1, 3]
    assert q.where(orders__0__sku="A-100").pluck("id").all() == [1, 3]
    assert q.where(orders__0__total__gt=500).pluck("id").all() == [3]
    assert q.where(orders__1__sku="B-200").pluck("id").all() == [1]


def test_direct_item_operators() -> None:
    nums = [1, 5, 10, 15, 20]
    assert Bushwhacker.from_iter(nums).where(__gte=10).all() == [10, 15, 20]
    assert Bushwhacker.from_iter(nums).where(__between=(5, 15)).all() == [5, 10, 15]
    assert Bushwhacker.from_iter(["foo", "bar", "baz"]).where(__startswith="ba").all() == [
        "bar",
        "baz",
    ]


def test_bq_boolean_composition(records: list[dict[str, object]]) -> None:
    q = Bushwhacker.from_iter(records)
    expr = (BQ(status="pending") | BQ(meta__tier__gte=3)) & ~BQ(name__icontains="charlie")
    assert q.where(expr).pluck("id").all() == [1, 2]

    # Combine BQ, plain callable, and kwargs in one .where()
    result = (
        q.where(
            BQ(status="active") | BQ(status="pending"),
            lambda r: len(r.get("tags", [])) >= 1,
            age__gte=24,
        )
        .pluck("id")
        .all()
    )
    assert result == [1, 2, 3]

    # exclude() negates the combined predicate
    assert q.exclude(status="active").pluck("id").all() == [2, 4]


def test_invalid_lookups() -> None:
    with pytest.raises(InvalidLookupError):
        Bushwhacker.from_iter([{"x": 1}]).where(x__between=(1, 2, 3))

    with pytest.raises(InvalidLookupError):
        Bushwhacker.from_iter([1, 2, 3]).where(__not_a_real_op=5)
