"""Custom exceptions for TreeBranch."""

from __future__ import annotations


class TreeBranchError(Exception):
    """Base exception for all TreeBranch errors.

    Example:
        ```python
        from treebranch import TreeBranch, TreeBranchError

        try:
            TreeBranch(invoices).find("invoices").each().one()
        except TreeBranchError as exc:
            print(exc)
        ```
    """


class NotFoundError(TreeBranchError):
    """Raised when a query expected at least one result but found none.

    Example:
        ```python
        from treebranch import TreeBranch, NotFoundError

        try:
            (
                TreeBranch(invoices)
                .find("invoices")
                .each()
                .where(status="cancelled")
                .one()
            )
        except NotFoundError:
            print("No cancelled invoices found")
        ```
    """


class MultipleResultsError(TreeBranchError):
    """Raised when `.one()` finds more than one matching result.

    Example:
        ```python
        from treebranch import TreeBranch, MultipleResultsError

        try:
            (
                TreeBranch(invoices)
                .find("invoices")
                .each()
                .where(status="overdue")
                .one()
            )
        except MultipleResultsError:
            print("Expected 1 overdue invoice, found 2 (inv-1, inv-3)")
        ```
    """


class InvalidLookupError(TreeBranchError):
    """Raised when a lookup expression or operator argument is invalid.

    Example:
        ```python
        from treebranch import TreeBranch, InvalidLookupError

        try:
            (
                TreeBranch(invoices)
                .find("invoices")
                .each()
                .where(amount__between=(100,))
                .all()
            )
        except InvalidLookupError:
            print("'between' requires a 2-tuple (low, high)")
        ```
    """
