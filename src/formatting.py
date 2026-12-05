"""Number formatting helpers (Indian rupee grouping and compact notation)."""

from __future__ import annotations

import math

import pandas as pd


def _is_missing(value: object) -> bool:
    if value is None:
        return True
    try:
        return bool(pd.isna(value)) or (isinstance(value, float) and math.isinf(value))
    except (TypeError, ValueError):
        return False


def inr(value: float | int | None, decimals: int = 0) -> str:
    """Format a number as Indian rupees with lakh/crore digit grouping."""
    if _is_missing(value):
        return "—"

    negative = float(value) < 0
    formatted = f"{abs(float(value)):.{decimals}f}"
    integer, _, fraction = formatted.partition(".")

    if len(integer) > 3:
        head, tail = integer[:-3], integer[-3:]
        groups: list[str] = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        integer = ",".join(groups) + "," + tail

    result = f"₹{integer}" + (f".{fraction}" if fraction else "")
    return f"-{result}" if negative else result


def inr_compact(value: float | int | None) -> str:
    """Format rupees in a compact form, e.g. ₹8.1L or ₹2.7Cr."""
    if _is_missing(value):
        return "—"

    amount = float(value)
    sign = "-" if amount < 0 else ""
    amount = abs(amount)

    if amount >= 1_00_00_000:
        return f"{sign}₹{amount / 1_00_00_000:.2f}Cr"
    if amount >= 1_00_000:
        return f"{sign}₹{amount / 1_00_000:.1f}L"
    if amount >= 1_000:
        return f"{sign}₹{amount / 1_000:.1f}K"
    return f"{sign}₹{amount:,.0f}"


def pct(value: float | None, decimals: int = 1) -> str:
    """Format a fraction as a percentage."""
    if _is_missing(value):
        return "—"
    return f"{float(value) * 100:.{decimals}f}%"


def number(value: float | int | None, decimals: int = 0) -> str:
    """Format a plain number with grouping."""
    if _is_missing(value):
        return "—"
    return f"{float(value):,.{decimals}f}"
