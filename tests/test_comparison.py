from decimal import Decimal

import pytest

from loansimulator.comparison import (
    LoanOffer,
    compare_loan_offers,
)


@pytest.fixture
def standard_offers():
    offer_a = LoanOffer(
        name="Offer A",
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    offer_b = LoanOffer(
        name="Offer B",
        principal=500000,
        annual_rate_percent=14,
        months=48,
    )

    return offer_a, offer_b


# 1. Standard comparison
def test_compare_two_loan_offers(standard_offers):
    offer_a, offer_b = standard_offers

    result = compare_loan_offers(
        offer_a,
        offer_b,
    )

    assert result.offer_a.monthly_emi == Decimal(
        "16607.15"
    )

    assert result.offer_b.monthly_emi == Decimal(
        "13663.24"
    )

    assert result.offer_a.total_interest == Decimal(
        "97857.63"
    )

    assert result.offer_b.total_interest == Decimal(
        "155835.38"
    )


def test_offer_a_has_lower_total_interest(
    standard_offers,
):
    result = compare_loan_offers(
        *standard_offers
    )

    assert result.lower_interest_offer == "Offer A"


def test_calculates_interest_savings(
    standard_offers,
):
    result = compare_loan_offers(
        *standard_offers
    )

    assert result.interest_savings == Decimal(
        "57977.75"
    )


# 2. Difference calculation tests
def test_difference_is_offer_b_minus_offer_a(
    standard_offers,
):
    result = compare_loan_offers(
        *standard_offers
    )

    assert result.emi_difference == Decimal(
        "-2943.91"
    )

    assert result.interest_difference == Decimal(
        "57977.75"
    )


def test_repayment_difference_matches_interest_difference(
    standard_offers,
):
    result = compare_loan_offers(
        *standard_offers
    )

    assert result.repayment_difference == result.interest_difference


# 3. Different interest rates
def test_lower_interest_rate_reduces_total_interest():
    offer_a = LoanOffer(
        name="Low Rate",
        principal=500000,
        annual_rate_percent=10,
        months=36,
    )

    offer_b = LoanOffer(
        name="High Rate",
        principal=500000,
        annual_rate_percent=15,
        months=36,
    )

    result = compare_loan_offers(
        offer_a,
        offer_b,
    )

    assert (
        result.offer_a.total_interest
        < result.offer_b.total_interest
    )


# 4. Different repayment durations
def test_longer_tenure_can_reduce_emi_but_increase_interest():
    offer_a = LoanOffer(
        name="Short Tenure",
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    offer_b = LoanOffer(
        name="Long Tenure",
        principal=500000,
        annual_rate_percent=12,
        months=60,
    )

    result = compare_loan_offers(
        offer_a,
        offer_b,
    )

    assert (
        result.offer_b.monthly_emi
        < result.offer_a.monthly_emi
    )

    assert (
        result.offer_b.total_interest
        > result.offer_a.total_interest
    )


# 5. Equal offers
def test_equal_offers_have_equal_interest():
    offer_a = LoanOffer(
        name="Offer A",
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    offer_b = LoanOffer(
        name="Offer B",
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    result = compare_loan_offers(
        offer_a,
        offer_b,
    )

    assert result.interest_difference == Decimal(
        "0.00"
    )

    assert result.interest_savings == Decimal(
        "0.00"
    )

    assert result.lower_interest_offer is None


# 6. Principal validation
def test_different_principal_is_rejected():
    offer_a = LoanOffer(
        name="Offer A",
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    offer_b = LoanOffer(
        name="Offer B",
        principal=600000,
        annual_rate_percent=12,
        months=36,
    )

    with pytest.raises(
        ValueError,
        match="same principal",
    ):

        compare_loan_offers(
            offer_a,
            offer_b,
        )


# 7. Invalid offer tests
def test_empty_offer_name_is_rejected():
    offer_a = LoanOffer(
        name=" ",
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    offer_b = LoanOffer(
        name="Offer B",
        principal=500000,
        annual_rate_percent=14,
        months=48,
    )

    with pytest.raises(
        ValueError,
        match="name cannot be empty",
    ):
        compare_loan_offers(
            offer_a,
            offer_b,
        )


def test_invalid_loan_duration_is_rejected():
    offer_a = LoanOffer(
        name="Offer A",
        principal=500000,
        annual_rate_percent=12,
        months=0,
    )

    offer_b = LoanOffer(
        name="Offer B",
        principal=500000,
        annual_rate_percent=14,
        months=48,
    )

    with pytest.raises(ValueError):
        compare_loan_offers(
            offer_a,
            offer_b,
        )


def test_non_loan_offer_is_rejected():
    offer_b = LoanOffer(
        name="Offer B",
        principal=500000,
        annual_rate_percent=14,
        months=48,
    )

    with pytest.raises(ValueError):
        compare_loan_offers(
            {"name": "Offer A"},
            offer_b,
        )
