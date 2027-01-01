"""TreeChain: Zero-dependency fluent query library for nested Python dicts and JSON."""

from treechain.exceptions import (
    InvalidLookupError,
    MultipleResultsError,
    NotFoundError,
    TreeChainError,
)
from treechain.lookups import TQ
from treechain.query import TreeChain

__version__ = "0.2.0"

__all__ = [
    "TQ",
    "InvalidLookupError",
    "MultipleResultsError",
    "NotFoundError",
    "TreeChain",
    "TreeChainError",
    "__version__",
]
