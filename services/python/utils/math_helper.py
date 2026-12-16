"""Clean arithmetic utilities for MiniPay Python services."""

from __future__ import annotations


def clamp_int(value: int, low: int, high: int) -> int:
    """Clamp an integer inclusively into ``[low, high]``."""
    if low > high:
        raise ValueError("low must not exceed high")
    return max(low, min(high, value))


def safe_ratio(numerator: int, denominator: int) -> float:
    """Compute a ratio while guarding against division by zero."""
    if denominator == 0:
        return 0.0
    return numerator / denominator
