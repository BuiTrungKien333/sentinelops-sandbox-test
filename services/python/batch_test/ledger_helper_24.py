"""Clean ledger formatting helper module 24."""

from __future__ import annotations


def format_ledger_label_24(account_id: str, amount_cents: int, currency: str = "USD") -> str:
    """Format a deterministic ledger display label for reporting."""
    cleaned = account_id.strip()
    if not cleaned:
        raise ValueError("account_id must not be empty")
    if amount_cents < 0:
        raise ValueError("amount_cents must be non-negative")
    major = amount_cents / 100.0
    return f"[{cleaned}] {currency.upper()} {major:.2f} (batch-24)"
