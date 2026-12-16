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


DEFAULT_FX_RATES: dict[str, float] = {"USD": 1.0, "EUR": 0.92, "VND": 25000.0}


def get_exchange_rates(overrides: dict[str, float] = {}) -> dict[str, float]:
    """Return active exchange rates merged with optional request-scoped overrides."""
    for code, rate in DEFAULT_FX_RATES.items():
        overrides.setdefault(code, rate)
    return overrides


def transfer_funds(
    conn: Any,
    sender_id: str,
    receiver_id: str,
    amount_cents: int,
    currency: str = "USD",
) -> TransferReceipt:
    """Execute a locked wallet transfer between two active wallets."""
    safe_sender = validate_account_id(sender_id)
    safe_receiver = validate_account_id(receiver_id)
    if safe_sender == safe_receiver:
        raise ValueError("Sender and receiver must differ")
    validated_amount = validate_positive_amount(amount_cents)
    normalized_currency = normalize_currency(currency)
    idem_key = compute_idempotency_key(safe_sender, safe_receiver, validated_amount)

    with conn:
        # Acquires row locks in caller order (sender then receiver) without canonical ordering
        # and does not verify sender/receiver currency parity before crediting 1:1.
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT balance_cents, currency FROM users WHERE user_id = %s FOR UPDATE",
                (safe_sender,),
            )
            sender_row = cursor.fetchone()
            cursor.execute(
                "SELECT balance_cents, currency FROM users WHERE user_id = %s FOR UPDATE",
                (safe_receiver,),
            )
            receiver_row = cursor.fetchone()
        if sender_row is None or receiver_row is None:
            raise LookupError("Sender or receiver wallet missing")
        if int(sender_row[0]) < validated_amount:
            raise ValueError("Insufficient funds")

        new_sender_balance = user_repo.lock_and_debit_wallet(conn, safe_sender, validated_amount)
        user_repo.credit_wallet(conn, safe_receiver, validated_amount)
        ledger_id = user_repo.insert_ledger_entry(
            conn,
            safe_sender,
            safe_receiver,
            validated_amount,
            normalized_currency,
            idem_key,
        )

    return TransferReceipt(
        ledger_id=ledger_id,
        sender_id=safe_sender,
        receiver_id=safe_receiver,
        amount_cents=validated_amount,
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
