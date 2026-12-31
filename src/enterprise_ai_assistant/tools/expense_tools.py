from decimal import Decimal

from langchain_core.tools import tool


@tool
def calculate_expense_total(
    amount: float,
    tax_rate: float
) -> dict:
    """Calculate the total expense including tax.
    The tax rate must be supplied as a percentage.
    """

    if amount < 0:
        raise ValueError("Amount cannot be negative")

    if not 0 <= tax_rate <= 100:
        raise ValueError("Invalid tax rate")

    base_amount = Decimal(str(amount))
    rate = Decimal(str(tax_rate))

    tax = (base_amount * rate / 100).quantize(
        Decimal("0.01")
    )

    total = base_amount + tax

    return {
        "amount": float(base_amount),
        "tax_rate": tax_rate,
        "tax_amount": float(tax),
        "total": float(total)
    }


@tool
def check_expense_approval(amount: float) -> dict:
    """Determine the required approval levels for
    a business expense amount in Nigerian naira.
    """

    if amount <= 0:
        raise ValueError("Amount must be positive")

    approvers = []

    if amount > 100000:
        approvers.append("Manager")

    if amount > 500000:
        approvers.append("Finance Director")

    return {
        "amount": amount,
        "currency": "NGN",
        "requires_approval": bool(approvers),
        "approvers": approvers
    }