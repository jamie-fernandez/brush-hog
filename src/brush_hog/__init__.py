"""BrushHog: Zero-dependency fluent query library for nested Python dicts and JSON."""

from brush_hog.exceptions import (
    BrushHogError,
    InvalidLookupError,
    MultipleResultsError,
    NotFoundError,
)
from brush_hog.lookups import BQ
from brush_hog.query import BrushHog

__version__ = "0.2.0"

__all__ = [
    "BQ",
    "BrushHog",
    "BrushHogError",
    "InvalidLookupError",
    "MultipleResultsError",
    "NotFoundError",
    "__version__",
]
