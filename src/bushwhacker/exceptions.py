"""Custom exceptions for Bushwhacker."""

from __future__ import annotations


class BushwhackerError(Exception):
    """Base exception for all Bushwhacker errors."""


class NotFoundError(BushwhackerError):
    """Raised when a query expected at least one result but found none."""


class MultipleResultsError(BushwhackerError):
    """Raised when `.one()` finds more than one matching result."""


class InvalidLookupError(BushwhackerError):
    """Raised when a lookup expression or operator argument is invalid."""
