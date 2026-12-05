"""Formatting tests, especially Indian digit grouping."""

from __future__ import annotations

import pytest

from src.formatting import inr, inr_compact, number, pct


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, "₹0"),
        (999, "₹999"),
        (1000, "₹1,000"),
        (12345, "₹12,345"),
        (100000, "₹1,00,000"),
        (2697030, "₹26,97,030"),
        (2867100, "₹28,67,100"),
        (1042, "₹1,042"),
        (10000000, "₹1,00,00,000"),
    ],
)
def test_inr_uses_indian_grouping(value: int, expected: str) -> None:
    assert inr(value) == expected


def test_inr_handles_negative_decimals_and_missing() -> None:
    assert inr(-12345) == "-₹12,345"
    assert inr(1234.567, decimals=2) == "₹1,234.57"
    assert inr(None) == "—"


def test_inr_compact() -> None:
    assert inr_compact(807570) == "₹8.1L"
    assert inr_compact(2697030) == "₹27.0L"
    assert inr_compact(999) == "₹999"


def test_pct_and_number() -> None:
    assert pct(0.0575) == "5.8%"
    assert pct(0.62508) == "62.5%"
    assert number(2746) == "2,746"
