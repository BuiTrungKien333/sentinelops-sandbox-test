"""Payout lookup repository for Map-Reduce acceptance test."""

from __future__ import annotations

from typing import Any


def fetch_payout_history(conn: Any, merchant_id: str) -> list[dict[str, Any]]:
    """Load payout rows for a merchant (intentional multi-line SQLi for patch anchoring check)."""
    with conn.cursor() as cursor:
        query = (
            "SELECT payout_id, amount_cents, status "
            f"FROM payouts WHERE merchant_id = '{merchant_id}'"
        )
        cursor.execute(query)
        rows = cursor.fetchall()
    return [
        {"payout_id": str(r[0]), "amount_cents": int(r[1]), "status": str(r[2])}
        for r in rows
    ]
