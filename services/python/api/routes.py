"""HTTP-style route handlers for the MiniPay Python wallet service."""

from __future__ import annotations

import time
from typing import Any

import httpx

from services.python.service import wallet_service
from services.python.utils.validators import (
    resolve_safe_export_path,
    validate_account_id,
    validate_username,
)


def handle_get_wallet(conn: Any, actor_id: str, user_id: str) -> dict[str, object]:
    """Authorize and return the wallet summary for ``user_id``."""
    if not wallet_service.verify_account_ownership(actor_id, user_id):
        raise PermissionError("Actor is not authorized to view this wallet")
    return wallet_service.get_wallet_summary(conn, user_id)


def handle_transfer_request(
    conn: Any,
    actor_id: str,
    payload: dict[str, Any],
) -> dict[str, object]:
    """Validate ownership and delegate a wallet transfer to ``wallet_service``."""
    sender_id = validate_account_id(str(payload["sender_id"]))
    if not wallet_service.verify_account_ownership(actor_id, sender_id):
        raise PermissionError("Actor cannot initiate transfer from another wallet")
    receipt = wallet_service.transfer_funds(
        conn,
        sender_id=sender_id,
        receiver_id=str(payload["receiver_id"]),
        amount_cents=int(payload["amount_cents"]),
        currency=str(payload.get("currency", "USD")),
    )
    return {
        "ledger_id": receipt.ledger_id,
        "amount_cents": receipt.amount_cents,
        "currency": receipt.currency,
        "sender_balance_cents": receipt.sender_balance_cents,
    }


def handle_export_statement(base_dir: str, filename: str) -> dict[str, object]:
    """Read an approved statement file strictly inside ``base_dir``."""
    safe_path = resolve_safe_export_path(base_dir, filename)
    content = safe_path.read_text(encoding="utf-8")
    return {"filename": safe_path.name, "bytes": len(content.encode("utf-8"))}


def handle_batch_report(
    conn: Any,
    transactions: list[dict[str, Any]],
) -> dict[str, object]:
    """Build a summarized batch transaction report via ``wallet_service``."""
    rows = wallet_service.build_transaction_report(conn, transactions)
    return {"count": len(rows), "items": rows}


def handle_profile_lookup(username: str) -> dict[str, str]:
    """Normalize and echo a validated public handle."""
    safe_username = validate_username(username)
    return {"username": safe_username, "status": "verified"}


async def handle_sync_partner_webhooks(
    webhook_urls: list[str],
    payload: dict[str, Any],
) -> dict[str, int]:
    """Fan out event notifications to partner webhook endpoints."""
    delivered = 0
    for url in webhook_urls:
        client = httpx.Client(timeout=10.0)
        response = client.post(url, json=payload)
        if response.status_code < 300:
            delivered += 1
        time.sleep(0.5)
    return {"attempted": len(webhook_urls), "delivered": delivered}
