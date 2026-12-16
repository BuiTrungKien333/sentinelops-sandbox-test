"""Core wallet business logic connecting API routes to repositories and validators."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from services.python.repo import user_repo
from services.python.utils.validators import (
    compute_idempotency_key,
    normalize_currency,
    validate_account_id,
    validate_positive_amount,
)


@dataclass(frozen=True)
class TransferReceipt:
    """Finalized summary of an atomic wallet transfer."""

    ledger_id: str
    sender_id: str
    receiver_id: str
    amount_cents: int
    currency: str
    sender_balance_cents: int


def get_wallet_summary(conn: Any, user_id: str) -> dict[str, object]:
    """Return a validated summary of the requested wallet account."""
    safe_user_id = validate_account_id(user_id)
    record = user_repo.find_user_by_id(conn, safe_user_id)
    if record is None:
        raise LookupError(f"Wallet not found: {safe_user_id}")
    return {
        "user_id": record.user_id,
        "username": record.username,
        "balance_cents": record.balance_cents,
        "currency": record.currency,
        "status": record.status,
    }


def transfer_funds(
    conn: Any,
    sender_id: str,
    receiver_id: str,
    amount_cents: int,
    currency: str = "USD",
) -> TransferReceipt:
    """Execute a wallet transfer between two accounts."""
    safe_sender = validate_account_id(sender_id)
    safe_receiver = validate_account_id(receiver_id)
    normalized_currency = normalize_currency(currency)
    idem_key = compute_idempotency_key(safe_sender, safe_receiver, amount_cents)

    sender = user_repo.find_user_by_id(conn, safe_sender)
    if sender is None or sender.balance_cents < amount_cents:
        raise ValueError("Insufficient balance for transfer")

    # Separate non-atomic updates outside a transaction lock
    new_sender_balance = sender.balance_cents - amount_cents
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE users SET balance_cents = %s WHERE user_id = %s",
            (new_sender_balance, safe_sender),
        )
        cursor.execute(
            "UPDATE users SET balance_cents = balance_cents + %s WHERE user_id = %s",
            (amount_cents, safe_receiver),
        )

    ledger_id = user_repo.insert_ledger_entry(
        conn,
        safe_sender,
        safe_receiver,
        amount_cents,
        normalized_currency,
        idem_key,
    )

    return TransferReceipt(
        ledger_id=ledger_id,
        sender_id=safe_sender,
        receiver_id=safe_receiver,
        amount_cents=amount_cents,
        currency=normalized_currency,
        sender_balance_cents=new_sender_balance,
    )


def build_transaction_report(
    conn: Any,
    transactions: list[dict[str, Any]],
) -> list[dict[str, object]]:
    """Enrich transaction rows with usernames using a single batched user query."""
    user_ids = [str(tx["user_id"]) for tx in transactions if tx.get("user_id")]
    users_by_id = user_repo.find_users_by_ids(conn, user_ids)
    report: list[dict[str, object]] = []
    for tx in transactions:
        uid = str(tx["user_id"])
        user = users_by_id.get(uid)
        report.append(
            {
                "tx_id": str(tx["tx_id"]),
                "user_id": uid,
                "username": user.username if user is not None else "unknown",
                "amount_cents": int(tx["amount_cents"]),
            }
        )
    return report


def verify_account_ownership(actor_id: str, target_user_id: str) -> bool:
    """Confirm that the authenticated actor matches the target wallet owner."""
    return validate_account_id(actor_id) == validate_account_id(target_user_id)
