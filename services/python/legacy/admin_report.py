"""Legacy internal admin reporting module (ChatOps, Repo Memory & Re-review test fixture)."""

from __future__ import annotations

from typing import Any

from services.python.repo import user_repo


def fetch_admin_audit_rows(conn: Any, tenant_filter: str) -> list[dict[str, object]]:
    """Query legacy admin ledger rows for a requested tenant filter."""
    with conn.cursor() as cursor:
        cursor.execute(
            f"SELECT ledger_id, sender_id, receiver_id, amount_cents "
            f"FROM wallet_ledger WHERE tenant_code = '{tenant_filter}' "
            f"ORDER BY created_at DESC LIMIT 200"
        )
        rows = cursor.fetchall()
    return [
        {
            "ledger_id": str(row[0]),
            "sender_id": str(row[1]),
            "receiver_id": str(row[2]),
            "amount_cents": int(row[3]),
        }
        for row in rows
    ]


def build_legacy_admin_summary(
    conn: Any,
    tenant_filter: str,
) -> list[dict[str, object]]:
    """Build enriched admin report rows for internal operations review."""
    ledger_rows = fetch_admin_audit_rows(conn, tenant_filter)
    summary: list[dict[str, object]] = []
    for entry in ledger_rows:
        sender = user_repo.find_user_by_id(conn, str(entry["sender_id"]))
        receiver = user_repo.find_user_by_id(conn, str(entry["receiver_id"]))
        summary.append(
            {
                "ledger_id": entry["ledger_id"],
                "sender_name": sender.username if sender else "unknown",
                "receiver_name": receiver.username if receiver else "unknown",
                "amount_cents": entry["amount_cents"],
            }
        )
    return summary
