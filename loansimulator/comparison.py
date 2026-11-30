from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


from loansimulator.calculator import (
    calculate_emi,
    build_amortization_schedule,
)


CENT = Decimal("0.01")


def _round_money(value: Decimal) -> Decimal:
    return value.quantize(
        CENT,
        rounding=ROUND_HALF_UP,
    )


@dataclass(frozen=True)
class LoanOffer:
    name: str
    principal: Decimal | int | float | str
    annual_rate_percent: Decimal | int | float | str
    months: int


@dataclass(frozen=True)
class LoanOfferResult:
    name: str
    principal: Decimal
    annual_rate_percent: Decimal
    months: int
    monthly_emi: Decimal
    total_repayment: Decimal
    total_interest: Decimal


@dataclass(frozen=True)
class LoanComparison:
    offer_a: LoanOfferResult
    offer_b: LoanOfferResult

    # Differences are calculated as Offer B - Offer A.
    emi_difference: Decimal
    repayment_difference: Decimal
    interest_difference: Decimal

    # None means both offers have equal total interest.
    lower_interest_offer: str | None

    # Always nonnegative.
    interest_savings: Decimal


def _build_offer_result(
    offer: LoanOffer,
) -> LoanOfferResult:
    if not isinstance(offer, LoanOffer):
        raise ValueError(
            "Each offer must be a LoanOffer instance."
        )

    if (
        not isinstance(offer.name, str)
        or not offer.name.strip()
    ):
        raise ValueError(
            "Loan offer name cannot be empty."
        )

    # Calculate EMI using the existing financial engine.
    emi = calculate_emi(
        principal=offer.principal,
        annual_rate_percent=offer.annual_rate_percent,
        months=offer.months,
    )

    # Generate the repayment schedule.
    schedule = build_amortization_schedule(
        principal=offer.principal,
        annual_rate_percent=offer.annual_rate_percent,
        months=offer.months,
    )

    # Calculate actual scheduled repayment.
    total_repayment = sum(
        (
            row["payment"]
            for row in schedule
        ),
        Decimal("0.00"),
    )

    # Calculate actual total interest.
    total_interest = sum(
        (
            row["interest"]
            for row in schedule
        ),
        Decimal("0.00"),
    )

    # Normalize the principal and rate for the result.
    principal = _round_money(
        Decimal(str(offer.principal))
    )

    annual_rate = Decimal(
        str(offer.annual_rate_percent)
    )

    return LoanOfferResult(
        name=offer.name.strip(),
        principal=principal,
        annual_rate_percent=annual_rate,
        months=offer.months,
        monthly_emi=emi,
        total_repayment=total_repayment,
        total_interest=total_interest,
    )


def compare_loan_offers(
    offer_a: LoanOffer,
    offer_b: LoanOffer,
) -> LoanComparison:
    result_a = _build_offer_result(offer_a)
    result_b = _build_offer_result(offer_b)

    # Fair comparison requires the same principal.
    if result_a.principal != result_b.principal:
        raise ValueError(
            "Both loan offers must have the same principal."
        )

    # Calculate financial differences.
    emi_difference = _round_money(
        result_b.monthly_emi - result_a.monthly_emi
    )

    repayment_difference = _round_money(
        result_b.total_repayment - result_a.total_repayment
    )

    interest_difference = _round_money(
        result_b.total_interest - result_a.total_interest
    )

    # Identify the offer with lower total interest.
    if result_a.total_interest < result_b.total_interest:
        lower_interest_offer = result_a.name

    elif result_b.total_interest < result_a.total_interest:
        lower_interest_offer = result_b.name

    else:
        lower_interest_offer = None

    return LoanComparison(
        offer_a=result_a,
        offer_b=result_b,
        emi_difference=emi_difference,
        repayment_difference=repayment_difference,
        interest_difference=interest_difference,
        lower_interest_offer=lower_interest_offer,
        interest_savings=abs(interest_difference),
    )
