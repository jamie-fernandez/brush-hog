"""Bushwhacker: Zero-dependency fluent query library for nested Python dicts and JSON."""

from bushwhacker.exceptions import (
    BushwhackerError,
    InvalidLookupError,
    MultipleResultsError,
    NotFoundError,
)
from bushwhacker.lookups import Q
from bushwhacker.query import Bushwhacker

__version__ = "0.1.0"

__all__ = [
    "Bushwhacker",
    "BushwhackerError",
    "InvalidLookupError",
    "MultipleResultsError",
    "NotFoundError",
    "Q",
    "__version__",
]
