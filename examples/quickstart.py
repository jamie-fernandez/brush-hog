"""Quick Start example showing a nested payload as a Python dict and JSON file."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from treebranch import TQ, TreeBranch

PAYLOAD: dict[str, Any] = {
    "tenant": "acme-corp",
    "regions": [
        {
            "name": "us-east",
            "accounts": [
                {
                    "id": "acc-1",
                    "tier": "enterprise",
                    "invoices": [
                        {
                            "id": "inv-1",
                            "status": "overdue",
                            "amount": 4500.0,
                            "currency": "USD",
                        },
                        {
                            "id": "inv-2",
                            "status": "paid",
                            "amount": 1200.0,
                            "currency": "USD",
                        },
                    ],
                },
                {
                    "id": "acc-2",
                    "tier": "starter",
                    "invoices": [
                        {
                            "id": "inv-3",
                            "status": "overdue",
                            "amount": 99.0,
                            "currency": "USD",
                        },
                    ],
                },
            ],
        },
        {
            "name": "eu-central",
            "accounts": [
                {
                    "id": "acc-3",
                    "tier": "enterprise",
                    "invoices": [
                        {
                            "id": "inv-4",
                            "status": "disputed",
                            "amount": 8200.0,
                            "currency": "EUR",
                        },
                    ],
                },
            ],
        },
    ],
}


def main() -> None:
    flagged_invoices = (
        TreeBranch(PAYLOAD)
        .find("accounts")
        .each()
        .where(tier="enterprise")
        .at("invoices")
        .each()
        .where(TQ(status="overdue") | TQ(status="disputed"), amount__gte=1000)
        .sort_by("amount", reverse=True)
        .select("id", "status", "amount", "currency")
        .all()
    )
    print("From Python dict:", flagged_invoices)

    json_path = Path(__file__).with_name("invoices.json")
    from_json = (
        TreeBranch.from_file(json_path)
        .find("accounts")
        .each()
        .where(tier="enterprise")
        .at("invoices")
        .each()
        .where(TQ(status="overdue") | TQ(status="disputed"), amount__gte=1000)
        .sort_by("amount", reverse=True)
        .select("id", "status", "amount", "currency")
        .all()
    )
    assert from_json == flagged_invoices


if __name__ == "__main__":
    main()
