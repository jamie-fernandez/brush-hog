"""Tests for lazy pipelines, projection, aggregation, and enterprise JSON workflows."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bushwhacker import BQ, Bushwhacker, MultipleResultsError, NotFoundError


def test_lazy_short_circuiting() -> None:
    """Verify `.first()`, `.exists()`, and `.take()` do not pull more items than needed."""
    counts = {"pulled": 0}

    def counting_gen():
        for i in range(1000):
            counts["pulled"] += 1
            yield {"id": i, "even": i % 2 == 0}

    # Using Bushwhacker(None).flat_map(...) keeps the generator completely lazy.
    q = Bushwhacker(None).flat_map(lambda _: counting_gen()).where(even=True, id__gte=10)

    first = q.first()
    assert first == {"id": 10, "even": True}
    assert counts["pulled"] == 11  # pulled 0..10 only, not 1000!

    counts["pulled"] = 0
    assert q.exists() is True
    assert counts["pulled"] == 11

    counts["pulled"] = 0
    assert q.take(3).pluck("id").all() == [10, 12, 14]
    assert counts["pulled"] == 15


def test_immutability_and_branching() -> None:
    payload = {
        "orders": [
            {"id": 1, "status": "paid", "total": 100},
            {"id": 2, "status": "refunded", "total": 50},
            {"id": 3, "status": "paid", "total": 200},
        ]
    }
    base = Bushwhacker(payload).at("orders").each()
    paid = base.where(status="paid")
    refunded = base.where(status="refunded")

    # Repeated terminal calls and sibling branches never exhaust or mutate each other
    assert paid.count() == 2
    assert paid.sum("total") == 300
    assert refunded.one()["id"] == 2
    assert base.count() == 3


def test_projection_reshaping_and_sorting() -> None:
    users = [
        {"id": 3, "secret": "x", "profile": {"name": "Cara", "age": 30}},
        {"id": 1, "secret": "y", "profile": {"name": "Ada", "age": None}},
        {"id": 2, "secret": "z", "profile": {"name": "Ben", "age": 25}},
    ]
    projected = (
        Bushwhacker.from_iter(users)
        .sort_by("profile__age")
        .select("id", name="profile__name", age="profile__age")
        .all()
    )
    assert projected == [
        {"id": 2, "name": "Ben", "age": 25},
        {"id": 3, "name": "Cara", "age": 30},
        {"id": 1, "name": "Ada", "age": None},
    ]

    omitted = Bushwhacker.from_iter(users).omit("secret").first()
    assert omitted == {"id": 3, "profile": {"name": "Cara", "age": 30}}


def test_unique_handles_unhashable_dicts_and_keys() -> None:
    items = [
        {"sku": "A", "meta": {"color": "red"}},
        {"sku": "B", "meta": {"color": "blue"}},
        {"sku": "A", "meta": {"color": "red"}},
        {"sku": "A", "meta": {"color": "green"}},
    ]
    assert len(Bushwhacker.from_iter(items).unique().all()) == 3
    assert Bushwhacker.from_iter(items).unique(key="sku").pluck("sku").all() == ["A", "B"]


def test_slicing_compact_tap_and_terminals() -> None:
    seen: list[int] = []
    q = Bushwhacker.from_iter([None, 10, 20, None, 30, 40, 50]).compact()
    assert q.skip(1).take(3).tap(seen.append).all() == [20, 30, 40]
    assert seen == [20, 30, 40]
    assert q.slice(1, 4, 2).all() == [20, 40]
    assert q.last() == 50
    assert bool(q) is True
    assert bool(q.where(__gt=999)) is False


def test_one_errors() -> None:
    with pytest.raises(NotFoundError):
        Bushwhacker.from_iter([]).one()
    with pytest.raises(MultipleResultsError):
        Bushwhacker.from_iter([1, 2]).one()
    assert Bushwhacker.from_iter([42]).one() == 42


def test_grouping_indexing_and_aggregations() -> None:
    items = [
        {"id": "a", "dept": "eng", "salary": 100},
        {"id": "b", "dept": "eng", "salary": 200},
        {"id": "c", "dept": "sales", "salary": 150},
        {"id": "d", "dept": "sales", "salary": None},
    ]
    q = Bushwhacker.from_iter(items)

    grouped = q.group_by("dept")
    assert set(grouped.keys()) == {"eng", "sales"}
    assert len(grouped["eng"]) == 2

    indexed = q.index_by("id")
    assert indexed["b"]["salary"] == 200

    assert q.sum("salary") == 450
    assert q.avg("salary") == 150.0
    assert q.min("salary") == 100
    assert q.max("salary") == 200
    assert q.stats("salary") == {
        "count": 3,
        "sum": 450,
        "avg": 150.0,
        "min": 100,
        "max": 200,
    }

    empty = Bushwhacker.from_iter([])
    assert empty.sum() == 0
    assert empty.avg() is None
    assert empty.min(default=-1) == -1
    assert empty.max(default=-1) == -1


def test_from_json_and_from_file(tmp_path: Path) -> None:
    payload = {"service": "billing", "events": [{"code": 200}, {"code": 500}]}
    raw = json.dumps(payload)
    assert Bushwhacker.from_json(raw).find("code").where(__gte=500).one() == 500

    file_path = tmp_path / "payload.json"
    file_path.write_text(raw, encoding="utf-8")
    assert Bushwhacker.from_file(file_path).at("service").one() == "billing"


def test_enterprise_nested_payload_workflow() -> None:
    """End-to-end test resembling a real Django/Flask enterprise JSON payload."""
    enterprise_payload = {
        "tenant": "acme-corp",
        "regions": [
            {
                "name": "us-east",
                "accounts": [
                    {
                        "id": "acc-1",
                        "tier": "enterprise",
                        "invoices": [
                            {
                                "id": "inv-1",
                                "status": "overdue",
                                "amount": 4500.0,
                                "currency": "USD",
                            },
                            {"id": "inv-2", "status": "paid", "amount": 1200.0, "currency": "USD"},
                        ],
                    },
                    {
                        "id": "acc-2",
                        "tier": "starter",
                        "invoices": [
                            {"id": "inv-3", "status": "overdue", "amount": 99.0, "currency": "USD"},
                        ],
                    },
                ],
            },
            {
                "name": "eu-central",
                "accounts": [
                    {
                        "id": "acc-3",
                        "tier": "enterprise",
                        "invoices": [
                            {
                                "id": "inv-4",
                                "status": "disputed",
                                "amount": 8200.0,
                                "currency": "EUR",
                            },
                        ],
                    }
                ],
            },
        ],
    }

    # Find all high-value overdue or disputed invoices across enterprise accounts
    flagged = (
        Bushwhacker(enterprise_payload)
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

    assert flagged == [
        {"id": "inv-4", "status": "disputed", "amount": 8200.0, "currency": "EUR"},
        {"id": "inv-1", "status": "overdue", "amount": 4500.0, "currency": "USD"},
    ]
