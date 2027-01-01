"""Bushwhacker: Zero-dependency fluent query library for nested Python dicts and JSON."""

from bushwhacker.exceptions import (
    BushwhackerError,
    InvalidLookupError,
    MultipleResultsError,
    NotFoundError,
)
from bushwhacker.lookups import BQ
from bushwhacker.query import Bushwhacker

__version__ = "0.1.0"

__all__ = [
    "BQ",
    "Bushwhacker",
    "BushwhackerError",
    "InvalidLookupError",
    "MultipleResultsError",
    "NotFoundError",
    "__version__",
]
