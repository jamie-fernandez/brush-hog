"""TreeBranch: Zero-dependency fluent query library for nested Python dicts and JSON."""

from treebranch.exceptions import (
    InvalidLookupError,
    MultipleResultsError,
    NotFoundError,
    TreeBranchError,
)
from treebranch.lookups import TQ
from treebranch.query import TreeBranch

__version__ = "0.2.0"

__all__ = [
    "TQ",
    "InvalidLookupError",
    "MultipleResultsError",
    "NotFoundError",
    "TreeBranch",
    "TreeBranchError",
    "__version__",
]
