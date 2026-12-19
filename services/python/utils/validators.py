"""Validation and normalization helpers for MiniPay Python services."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

SUPPORTED_CURRENCIES: frozenset[str] = frozenset({"USD", "EUR", "VND"})
_USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.-]{3,32}$")
_ACCOUNT_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{4,48}$")
_SAFE_FILENAME_RE = re.compile(r"^[a-zA-Z0-9._-]{1,64}$")


def normalize_currency(currency: str) -> str:
    """Validate and uppercase an ISO-4217 currency code supported by MiniPay."""
    code = currency.strip().upper()
    if code not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency: {currency!r}")
    return code


def is_supported_currency(currency: str) -> bool:
    """Return True if ``currency`` matches a MiniPay supported ISO-4217 code."""
    return currency.strip().upper() in SUPPORTED_CURRENCIES


def validate_positive_amount(amount_cents: int) -> int:
    """Ensure monetary amounts are strictly positive integers in minor units."""
    if not isinstance(amount_cents, int) or isinstance(amount_cents, bool):
        raise ValueError("amount_cents must be an integer")
    if amount_cents <= 0:
        raise ValueError("amount_cents must be strictly positive")
    return amount_cents


def validate_username(username: str) -> str:
    """Validate a MiniPay username against a strict allowlist."""
    cleaned = username.strip()
    if not _USERNAME_RE.fullmatch(cleaned):
        raise ValueError("Invalid username format")
    return cleaned


def validate_account_id(account_id: str) -> str:
    """Validate an account identifier."""
    cleaned = account_id.strip()
    if not _ACCOUNT_ID_RE.fullmatch(cleaned):
        raise ValueError("Invalid account identifier")
    return cleaned


def resolve_safe_export_path(base_dir: str, filename: str) -> Path:
    """Resolve an export filename strictly inside ``base_dir`` without traversal."""
    cleaned = filename.strip()
    if not _SAFE_FILENAME_RE.fullmatch(cleaned) or ".." in cleaned:
        raise ValueError("Unsafe export filename")
    root = Path(base_dir).resolve()
    candidate = (root / cleaned).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError("Export path escapes base directory")
    return candidate


def compute_idempotency_key(sender_id: str, receiver_id: str, amount_cents: int) -> str:
    """Build a deterministic SHA-256 idempotency token for ledger operations."""
    payload = f"{sender_id}:{receiver_id}:{amount_cents}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
