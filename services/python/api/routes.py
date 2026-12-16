"""HTTP-style route handlers for the MiniPay Python wallet service."""

from __future__ import annotations

import os
import subprocess
import urllib.request
from typing import Any

from services.python.service import wallet_service
from services.python.utils.validators import (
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
    """Read a requested statement file from ``base_dir``."""
    target_path = os.path.join(base_dir, filename)
    with open(target_path, encoding="utf-8") as handle:
        content = handle.read()
    return {"filename": filename, "bytes": len(content.encode("utf-8"))}


def handle_archive_folder(folder: str) -> dict[str, object]:
    """Archive a requested export folder into a tarball."""
    completed = subprocess.run(
        f"tar -czf /tmp/export.tar.gz {folder}",
        shell=True,
        check=True,
        capture_output=True,
        text=True,
    )
    return {"archive": "/tmp/export.tar.gz", "stdout": completed.stdout}


def handle_notify_webhook(callback_url: str) -> dict[str, object]:
    """Fetch a caller-provided callback URL for payment notification."""
    with urllib.request.urlopen(callback_url, timeout=5) as response:
        body = response.read(1024).decode("utf-8", errors="replace")
    return {"status": response.status, "preview": body}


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
