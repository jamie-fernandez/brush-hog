"""Custom exceptions for BrushHog."""

from __future__ import annotations


class BrushHogError(Exception):
    """Base exception for all BrushHog errors.

    Example:
        ```python
        from brush_hog import BrushHog, BrushHogError

        try:
            BrushHog.from_file("examples/invoices.json").find("invoices").each().one()
        except BrushHogError as exc:
            print(exc)
        ```
    """


class NotFoundError(BrushHogError):
    """Raised when a query expected at least one result but found none.

    Example:
        ```python
        from brush_hog import BrushHog, NotFoundError

        try:
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .where(status="cancelled")
                .one()
            )
        except NotFoundError:
            print("No cancelled invoices found")
        ```
    """


class MultipleResultsError(BrushHogError):
    """Raised when `.one()` finds more than one matching result.

    Example:
        ```python
        from brush_hog import BrushHog, MultipleResultsError

        try:
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .where(status="overdue")
                .one()
            )
        except MultipleResultsError:
            print("Expected 1 overdue invoice, found 2 (inv-1, inv-3)")
        ```
    """


class InvalidLookupError(BrushHogError):
    """Raised when a lookup expression or operator argument is invalid.

    Example:
        ```python
        from brush_hog import BrushHog, InvalidLookupError

        try:
            (
                BrushHog.from_file("examples/invoices.json")
                .find("invoices")
                .each()
                .where(amount__between=(100,))
                .all()
            )
        except InvalidLookupError:
            print("'between' requires a 2-tuple (low, high)")
        ```
    """
