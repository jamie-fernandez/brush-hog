"""Bushhog: Zero-dependency fluent query library for nested Python dicts and JSON."""

from bushhog.exceptions import (
    BushhogError,
    InvalidLookupError,
    MultipleResultsError,
    NotFoundError,
)
from bushhog.lookups import BQ
from bushhog.query import Bushhog

__version__ = "0.1.0"

__all__ = [
    "BQ",
    "Bushhog",
    "BushhogError",
    "InvalidLookupError",
    "MultipleResultsError",
    "NotFoundError",
    "__version__",
]
