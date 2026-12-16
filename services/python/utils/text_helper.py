"""Clean text normalization helpers for MiniPay Python services."""

from __future__ import annotations


def collapse_whitespace(value: str) -> str:
    """Trim surrounding whitespace and collapse internal runs to single spaces."""
    return " ".join(value.split())


def truncate_label(value: str, max_len: int = 64) -> str:
    """Truncate display text safely to ``max_len`` characters."""
    if max_len < 1:
        raise ValueError("max_len must be >= 1")
    cleaned = collapse_whitespace(value)
    return cleaned[:max_len]
