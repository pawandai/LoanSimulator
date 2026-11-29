# LoanSimulator Financial Calculation Engine.

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import TypeAlias


NumberLike: TypeAlias = Decimal | int | float | str

CENT = Decimal("0.01")
ONE_HUNDRED = Decimal("100")
MONTHS_PER_YEAR = Decimal("12")


def _to_decimal(value: NumberLike, field_name: str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a number.")

    try:
        result = (
            value if isinstance(value, Decimal)
            else Decimal(str(value))
        )
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(
            f"{field_name} must be a valid number."
        ) from exc

    if not result.is_finite():
        raise ValueError(f"{field_name} must be finite.")

    return result


# Round money to two decimal places.
def _round_money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _validate_loan_inputs(
    principal: NumberLike,
    annual_rate_percent: NumberLike,
    months: int,
) -> tuple[Decimal, Decimal, int]:
    principal_amount = _round_money(
        _to_decimal(principal, "Principal")
    )

    annual_rate = _to_decimal(
        annual_rate_percent,
        "Annual interest rate",
    )

    if principal_amount <= 0:
        raise ValueError("Principal must be greater than zero.")

    if annual_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if isinstance(months, bool) or not isinstance(months, int):
        raise ValueError("Loan duration must be an integer.")

    if months <= 0:
        raise ValueError("Loan duration must be positive.")

    return principal_amount, annual_rate, months


def _calculate_emi(
    principal: Decimal,
    annual_rate: Decimal,
    months: int,
) -> Decimal:
    monthly_rate = annual_rate / (
        ONE_HUNDRED * MONTHS_PER_YEAR
    )

    if monthly_rate == 0:
        return _round_money(principal / Decimal(months))

    factor = (Decimal("1") + monthly_rate) ** months

    emi = (
        principal * monthly_rate * factor
    ) / (factor - Decimal("1"))

    return _round_money(emi)


def calculate_emi(
    principal: NumberLike,
    annual_rate_percent: NumberLike,
    months: int,
) -> Decimal:
    """
    Calculate the fixed monthly installment.

    Assumption:
        Fixed annual nominal rate with monthly reducing-balance
        interest and monthly repayment.
    """

    principal_amount, annual_rate, duration = (
        _validate_loan_inputs(
            principal,
            annual_rate_percent,
            months,
        )
    )

    return _calculate_emi(
        principal_amount,
        annual_rate,
        duration,
    )


def build_amortization_schedule(
    principal: NumberLike,
    annual_rate_percent: NumberLike,
    months: int,
) -> list[dict[str, int | Decimal]]:
    """
    Generate a month-by-month loan repayment schedule.

    Each row contains:
        month
        payment
        principal_paid
        interest
        remaining_balance
    """

    principal_amount, annual_rate, duration = (
        _validate_loan_inputs(
            principal,
            annual_rate_percent,
            months,
        )
    )

    monthly_rate = annual_rate / (
        ONE_HUNDRED * MONTHS_PER_YEAR
    )

    regular_payment = _calculate_emi(
        principal_amount,
        annual_rate,
        duration,
    )

    first_month_interest = _round_money(
        principal_amount * monthly_rate
    )

    if regular_payment <= first_month_interest:
        raise ValueError(
            "Rounded EMI is insufficient to reduce "
            "the principal balance."
        )

    balance = principal_amount
    schedule: list[dict[str, int | Decimal]] = []

    for month in range(1, duration + 1):

        interest = _round_money(
            balance * monthly_rate
        )

        amount_due = _round_money(
            balance + interest
        )

        # Adjust the final installment to clear
        # any remaining balance caused by rounding.
        if month == duration or regular_payment >= amount_due:
            payment = amount_due
        else:
            payment = regular_payment

        principal_paid = _round_money(
            payment - interest
        )

        if principal_paid <= 0:
            raise ValueError(
                "Payment does not reduce the loan balance."
            )

        if principal_paid > balance:
            principal_paid = balance
            payment = _round_money(
                principal_paid + interest
            )

        balance = _round_money(
            balance - principal_paid
        )

        schedule.append({
            "month": month,
            "payment": payment,
            "principal_paid": principal_paid,
            "interest": interest,
            "remaining_balance": balance,
        })

        if balance == 0:
            break

    return schedule


def calculate_dti(
    gross_monthly_income: NumberLike,
    existing_monthly_debt: NumberLike,
    proposed_monthly_payment: NumberLike,
) -> Decimal:
    income = _round_money(
        _to_decimal(gross_monthly_income, "Gross monthly income")
    )

    existing_debt = _round_money(
        _to_decimal(existing_monthly_debt, "Existing monthly debt")
    )

    proposed_payment = _round_money(
        _to_decimal(proposed_monthly_payment, "Proposed payment")
    )

    if income <= 0:
        raise ValueError("Gross monthly income must be positive.")

    if existing_debt < 0:
        raise ValueError("Existing debt cannot be negative.")

    if proposed_payment < 0:
        raise ValueError("Proposed payment cannot be negative.")

    total_monthly_debt = existing_debt + proposed_payment

    dti = (total_monthly_debt / income) * ONE_HUNDRED

    return _round_money(dti)
