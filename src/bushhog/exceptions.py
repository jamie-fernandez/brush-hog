"""Custom exceptions for Bushhog."""

from __future__ import annotations


class BushhogError(Exception):
    """Base exception for all Bushhog errors."""


class NotFoundError(BushhogError):
    """Raised when a query expected at least one result but found none."""


class MultipleResultsError(BushhogError):
    """Raised when `.one()` finds more than one matching result."""


class InvalidLookupError(BushhogError):
    """Raised when a lookup expression or operator argument is invalid."""
