---
description: Execute lazy TreeBranch queries and compute counts, groups, indexes, sums, averages, and summary stats on nested Python data.
---

# 📊 Results & Aggregations

Terminal methods execute the lazy pipeline and return concrete Python values.

## Retrieving items (`.all()`, `.first()`, `.last()`, `.one()`)

```python
from treebranch import TreeBranch, MultipleResultsError, NotFoundError

q = TreeBranch.from_iter([10, 20, 30])

q.all()  # [10, 20, 30]
q.first()  # 10 (short-circuits after 1st match)
q.last()  # 30
q.where(__gt=99).first(default=-1)  # -1
```

Use `.one()` when you expect **exactly one** match—it raises `NotFoundError` if empty and `MultipleResultsError` if more than one item matches:

```python
TreeBranch.from_iter([42]).one()  # 42
```

## Counting & existence (`.count()`, `.exists()`, `bool()`)

```python
q = TreeBranch.from_iter([10, 20, 30])

q.count()  # 3
q.exists()  # True (short-circuits on 1st match)
bool(q.where(__gt=99))  # False
```

## Grouping & indexing (`.group_by()`, `.index_by()`)

```python
from treebranch import TreeBranch

staff = [
    {"id": "a", "dept": "eng", "salary": 100},
    {"id": "b", "dept": "eng", "salary": 200},
    {"id": "c", "dept": "sales", "salary": 150},
    {"id": "d", "dept": "sales", "salary": None},
]

q = TreeBranch.from_iter(staff)

by_dept = q.group_by("dept")
# {"eng": [...2 items...], "sales": [...2 items...]}

by_id = q.index_by("id")
# {"a": {...}, "b": {...}, "c": {...}, "d": {...}}
```

## Numeric aggregations (`.sum()`, `.avg()`, `.min()`, `.max()`, `.stats()`)

Non-numeric and `None` values are automatically ignored:

```python
q.sum("salary")  # 450
q.avg("salary")  # 150.0
q.min("salary")  # 100
q.max("salary")  # 200
q.stats("salary")
# {"count": 3, "sum": 450, "avg": 150.0, "min": 100, "max": 200}
```
