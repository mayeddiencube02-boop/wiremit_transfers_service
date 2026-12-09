from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize(
    "amount, expected",
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_expected_cases_from_brief(amount, expected):
    assert calculate_fee(amount) == Decimal(expected)


def test_minimum_fee_boundary():
    # 66.66 * 3% = 1.9998 -> rounds to 2.00
    assert calculate_fee("66.66") == Decimal("2.00")


def test_just_above_minimum():
    # 70.00 * 3% = 2.10, above the minimum so no override
    assert calculate_fee("70.00") == Decimal("2.10")


def test_rounds_half_up():
    # 75.50 * 3% = 2.265 -> 2.27 (round half up, not banker's rounding)
    assert calculate_fee("75.50") == Decimal("2.27")


def test_accepts_float_and_int():
    assert calculate_fee(100) == Decimal("3.00")
    assert calculate_fee(66.67) == Decimal("2.00")


@pytest.mark.parametrize("bad", ["9.99", "0", "-5", "1000.01", "5000"])
def test_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        calculate_fee(bad)