"""Custom exceptions for TreeChain."""

from __future__ import annotations


class TreeChainError(Exception):
    """Base exception for all TreeChain errors.

    Example:
        ```python
        from treechain import TreeChain, TreeChainError

        try:
            TreeChain(invoices).find("invoices").each().one()
        except TreeChainError as exc:
            print(exc)
        ```
    """


class NotFoundError(TreeChainError):
    """Raised when a query expected at least one result but found none.

    Example:
        ```python
        from treechain import TreeChain, NotFoundError

        try:
            (
                TreeChain(invoices)
                .find("invoices")
                .each()
                .where(status="cancelled")
                .one()
            )
        except NotFoundError:
            print("No cancelled invoices found")
        ```
    """


class MultipleResultsError(TreeChainError):
    """Raised when `.one()` finds more than one matching result.

    Example:
        ```python
        from treechain import TreeChain, MultipleResultsError

        try:
            (
                TreeChain(invoices)
                .find("invoices")
                .each()
                .where(status="overdue")
                .one()
            )
        except MultipleResultsError:
            print("Expected 1 overdue invoice, found 2 (inv-1, inv-3)")
        ```
    """


class InvalidLookupError(TreeChainError):
    """Raised when a lookup expression or operator argument is invalid.

    Example:
        ```python
        from treechain import TreeChain, InvalidLookupError

        try:
            (
                TreeChain(invoices)
                .find("invoices")
                .each()
                .where(amount__between=(100,))
                .all()
            )
        except InvalidLookupError:
            print("'between' requires a 2-tuple (low, high)")
        ```
    """
