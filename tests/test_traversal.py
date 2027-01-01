"""Tests for navigation, deep search, walking, and cycle safety."""

from __future__ import annotations

from bushwhacker import Bushwhacker


def test_at_and_get_navigation() -> None:
    data = {"org": {"departments": [{"name": "Eng", "head": "Ada"}, {"name": "Ops"}]}}
    assert Bushwhacker(data).at("org", "departments", 0, "head").first() == "Ada"
    assert Bushwhacker(data).get("org", "departments", 1, "head").first() is None
    assert Bushwhacker(data).at("org", "departments", 1, "head", default="TBD").first() == "TBD"
    assert Bushwhacker(data).at("org", "missing", "path").exists() is False


def test_find_recursive_and_max_depth() -> None:
    tree = {
        "id": "root",
        "children": [
            {"id": "c1", "children": [{"id": "c1-1"}, {"id": "c1-2"}]},
            {"id": "c2", "meta": {"id": "c2-meta"}},
        ],
    }
    assert Bushwhacker(tree).find("id").all() == ["root", "c1", "c1-1", "c1-2", "c2", "c2-meta"]
    assert Bushwhacker(tree).find("id", max_depth=0).all() == ["root"]
    assert Bushwhacker(tree).find("id", max_depth=2).all() == ["root", "c1", "c2"]


def test_find_where_recursive() -> None:
    payload = {
        "regions": {
            "na": {
                "warehouses": [
                    {"type": "warehouse", "code": "NA-1", "capacity": 500},
                    {"type": "warehouse", "code": "NA-2", "capacity": 1200},
                ]
            },
            "eu": {
                "hub": {"type": "warehouse", "code": "EU-1", "capacity": 900},
            },
        }
    }
    codes = (
        Bushwhacker(payload)
        .find_where(type="warehouse", capacity__gte=900)
        .pluck("code")
        .all()
    )
    assert codes == ["NA-2", "EU-1"]


def test_walk_yields_paths_and_values() -> None:
    data = {"a": [10, {"b": 20}]}
    walked = Bushwhacker(data).walk().all()
    assert ((), data) in walked
    assert (("a",), [10, {"b": 20}]) in walked
    assert (("a", 0), 10) in walked
    assert (("a", 1, "b"), 20) in walked

    # Filtering walk output to locate exact paths of matching leaves
    leaf_paths = (
        Bushwhacker(data)
        .walk()
        .where(lambda pair: pair[1] == 20)
        .map(lambda pair: pair[0])
        .all()
    )
    assert leaf_paths == [("a", 1, "b")]


def test_each_keys_values_entries_flatten() -> None:
    data = {"a": [1, 2], "b": [3, 4], "c": None}
    assert Bushwhacker(data).keys().all() == ["a", "b", "c"]
    assert Bushwhacker(data).values().each().all() == [1, 2, 3, 4]
    non_null_keys = (
        Bushwhacker(data)
        .entries()
        .where(lambda kv: kv[1] is not None)
        .map(lambda kv: kv[0])
        .all()
    )
    assert non_null_keys == ["a", "b"]

    nested = [[[1, 2], [3]], [[4]]]
    assert Bushwhacker(nested).flatten(depth=1).all() == [[[1, 2], [3]], [[4]]]
    assert Bushwhacker(nested).flatten(depth=2).all() == [[1, 2], [3], [4]]
    assert Bushwhacker(nested).flatten(depth=3).all() == [1, 2, 3, 4]
    assert Bushwhacker(nested).flatten(depth=None).all() == [1, 2, 3, 4]


def test_cycle_safety() -> None:
    cyclic: dict[str, object] = {"name": "loop"}
    cyclic["self"] = cyclic

    assert Bushwhacker(cyclic).find("name").all() == ["loop"]
    assert Bushwhacker(cyclic).find_where(name="loop").count() == 1
    assert Bushwhacker(cyclic).walk().count() == 2  # root + ("name",)

    cyclic_list: list[object] = [1, 2]
    cyclic_list.append(cyclic_list)
    assert Bushwhacker(cyclic_list).flatten(depth=None).all() == [1, 2]
