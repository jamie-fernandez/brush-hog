"""Custom exceptions for BrushHog."""

from __future__ import annotations


class BrushHogError(Exception):
    """Base exception for all BrushHog errors."""


class NotFoundError(BrushHogError):
    """Raised when a query expected at least one result but found none."""


class MultipleResultsError(BrushHogError):
    """Raised when `.one()` finds more than one matching result."""


class InvalidLookupError(BrushHogError):
    """Raised when a lookup expression or operator argument is invalid."""
