from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
CENT = Decimal("0.01")


def calculate_fee(amount) -> Decimal:
    """Return the fee for a transfer amount: 3%, minimum USD 2.00."""
    # Convert via str so a float like 66.67 doesn't carry binary noise
    amount = Decimal(str(amount))

    if amount < MIN_AMOUNT or amount > MAX_AMOUNT:
        raise ValueError(
            f"Amount must be between {MIN_AMOUNT} and {MAX_AMOUNT} USD"
        )

    fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MIN_FEE)