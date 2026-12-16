"""Clean minor-unit currency conversion helpers."""

from __future__ import annotations

MINOR_UNIT_FACTORS: dict[str, int] = {"USD": 100, "EUR": 100, "VND": 1}


def format_minor_units(amount_minor: int, currency: str) -> str:
    """Render an integer minor-unit amount cleanly without float drift."""
    code = currency.strip().upper()
    factor = MINOR_UNIT_FACTORS.get(code)
    if factor is None:
        raise ValueError(f"Unsupported currency: {currency!r}")
    if factor == 1:
        return f"{code} {amount_minor}"
    whole, frac = divmod(abs(amount_minor), factor)
    sign = "-" if amount_minor < 0 else ""
    return f"{code} {sign}{whole}.{frac:02d}"
