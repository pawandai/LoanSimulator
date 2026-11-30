import itertools
from decimal import Decimal

import pytest

from loansimulator.calculator import (
    build_amortization_schedule,
    calculate_dti,
    calculate_emi,
)


def test_calculate_emi_for_standard_loan():
    # Arrange
    principal = 500000
    annual_rate = 12
    months = 36

    # Act
    result = calculate_emi(
        principal,
        annual_rate,
        months,
    )

    # Assert
    assert result == Decimal("16607.15")

def test_calculate_emi_for_zero_interest():
    result = calculate_emi(
        principal=120000,
        annual_rate_percent=0,
        months=12,
    )

    assert result == Decimal("10000.00")

@pytest.mark.parametrize(
    "principal, annual_rate, months, expected",
    [
        (
            500000,
            12,
            36,
            Decimal("16607.15"),
        ),
        (
            120000,
            0,
            12,
            Decimal("10000.00"),
        ),
        (
            100000,
            0,
            10,
            Decimal("10000.00"),
        ),
        (
            Decimal("100000.00"),
            Decimal(12),
            12,
            Decimal("8884.88"),
        ),
    ],
)
def test_calculate_emi_with_different_inputs(
    principal,
    annual_rate,
    months,
    expected,
):

    result = calculate_emi(
        principal,
        annual_rate,
        months,
    )

    assert result == expected

@pytest.mark.parametrize(
    "principal, exception",
    [
        (0, ValueError),
        (-100, ValueError),
        ("abc", ValueError),
        ("NaN", ValueError),
        ("Infinity", ValueError),
        (True, TypeError),
    ],
)
def test_calculate_emi_rejects_invalid_principal(
    principal,
    exception,
):
    with pytest.raises(exception):

        calculate_emi(
            principal,
            12,
            36,
        )

@pytest.mark.parametrize(
    "annual_rate, exception",
    [
        (-1, ValueError),
        ("abc", ValueError),
        ("NaN", ValueError),
        ("Infinity", ValueError),
        (True, TypeError),
    ],
)
def test_calculate_emi_rejects_invalid_interest_rate(
    annual_rate,
    exception,
):
    with pytest.raises(exception):

        calculate_emi(
            500000,
            annual_rate,
            36,
        )

@pytest.mark.parametrize(
    "months, exception",
    [
        (0, ValueError),
        (-1, ValueError),
        (36.0, TypeError),
        (True, TypeError),
        ("36", TypeError),
    ],
)
def test_calculate_emi_rejects_invalid_duration(
    months,
    exception,
):
    with pytest.raises(exception):

        calculate_emi(
            500000,
            12,
            months,
        )

def test_amortization_schedule_has_correct_length():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    assert len(schedule) == 36

def test_amortization_schedule_fully_repays_loan():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    assert schedule[-1]["remaining_balance"] == Decimal(
        "0.00"
    )

def test_amortization_schedule_principal_total():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    total_principal = sum(
        (
            row["principal_paid"]
            for row in schedule
        ),
        Decimal("0.00"),
    )

    assert total_principal == Decimal("500000.00")

def test_amortization_schedule_total_interest():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    total_interest = sum(
        (
            row["interest"]
            for row in schedule
        ),
        Decimal("0.00"),
    )

    assert total_interest == Decimal("97857.63")

def test_total_repayment_equals_principal_plus_interest():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    total_payment = sum(
        (
            row["payment"]
            for row in schedule
        ),
        Decimal("0.00"),
    )

    total_principal = sum(
        (
            row["principal_paid"]
            for row in schedule
        ),
        Decimal("0.00"),
    )

    total_interest = sum(
        (
            row["interest"]
            for row in schedule
        ),
        Decimal("0.00"),
    )

    assert total_payment == (
        total_principal + total_interest
    )

def test_outstanding_balance_never_increases():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    balances = [
        Decimal("500000.00"),
        *[
            row["remaining_balance"]
            for row in schedule
        ],
    ]

    for previous, current in itertools.pairwise(balances):

        assert current <= previous

def test_monthly_interest_does_not_increase():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    interests = [
        row["interest"]
        for row in schedule
    ]

    for previous, current in itertools.pairwise(interests):

        assert current <= previous

def test_final_payment_adjusts_for_rounding():
    schedule = build_amortization_schedule(
        principal=500000,
        annual_rate_percent=12,
        months=36,
    )

    assert schedule[-1]["payment"] == Decimal(
        "16607.38"
    )

def test_calculate_dti():
    result = calculate_dti(
        gross_monthly_income=80000,
        existing_monthly_debt=10000,
        proposed_monthly_payment=Decimal("16607.15"),
    )

    assert result == Decimal("33.26")

def test_calculate_dti_above_100_percent():
    result = calculate_dti(
        gross_monthly_income=50000,
        existing_monthly_debt=30000,
        proposed_monthly_payment=25000,
    )

    assert result == Decimal("110.00")

def test_calculate_dti_with_zero_debt():
    result = calculate_dti(
        gross_monthly_income=80000,
        existing_monthly_debt=0,
        proposed_monthly_payment=0,
    )

    assert result == Decimal("0.00")

@pytest.mark.parametrize(
    "income, exception",
    [
        (0, ValueError),
        (-100, ValueError),
        ("NaN", ValueError),
        (True, TypeError),
    ],
)
def test_dti_rejects_invalid_income(income, exception):
    with pytest.raises(exception):

        calculate_dti(
            gross_monthly_income=income,
            existing_monthly_debt=10000,
            proposed_monthly_payment=5000,
        )

@pytest.mark.parametrize(
    "debt, exception",
    [
        (-1, ValueError),
        ("abc", ValueError),
        ("NaN", ValueError),
        (True, TypeError),
    ],
)
def test_dti_rejects_invalid_existing_debt(debt, exception):
    with pytest.raises(exception):

        calculate_dti(
            gross_monthly_income=80000,
            existing_monthly_debt=debt,
            proposed_monthly_payment=5000,
        )

@pytest.mark.parametrize(
    "payment, exception",
    [
        (-1, ValueError),
        ("abc", ValueError),
        ("NaN", ValueError),
        (True, TypeError),
    ],
)
def test_dti_rejects_invalid_proposed_payment(payment, exception):
    with pytest.raises(exception):

        calculate_dti(
            gross_monthly_income=80000,
            existing_monthly_debt=10000,
            proposed_monthly_payment=payment,
        )
