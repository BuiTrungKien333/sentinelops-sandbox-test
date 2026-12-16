"""Clean UTC date helpers for MiniPay Python services."""

from __future__ import annotations

from datetime import datetime, timezone


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def is_expired(expires_at: datetime, now: datetime | None = None) -> bool:
    """Check whether ``expires_at`` has passed relative to UTC now."""
    reference = now or datetime.now(timezone.utc)
    return expires_at <= reference
