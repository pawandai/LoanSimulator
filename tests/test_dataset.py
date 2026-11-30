import numpy as np
import pandas as pd
import pytest

from loansimulator.dataset import generate_loan_dataset

from loansimulator.validation import (
    DatasetValidationError,
    validate_loan_dataset,
)


@pytest.fixture
def valid_dataset():
    """Create a reusable valid dataset."""

    return generate_loan_dataset(
        n_records=20,
        seed=42,
    )


# 1. Successful validation
def test_valid_dataset_passes_validation(valid_dataset):
    result = validate_loan_dataset(
        valid_dataset
    )

    assert result is None


def test_dataset_passes_expected_record_count(valid_dataset):
    result = validate_loan_dataset(
        valid_dataset,
        expected_records=20,
    )

    assert result is None


# 2. Dataset structure tests
def test_empty_dataset_is_rejected():
    df = pd.DataFrame()

    with pytest.raises(
        DatasetValidationError,
        match="cannot be empty",
    ):

        validate_loan_dataset(df)


def test_missing_required_column_is_rejected(valid_dataset):
    df = valid_dataset.drop(
        columns=["dti_pct"]
    )

    with pytest.raises(
        DatasetValidationError,
        match="Missing required columns",
    ):

        validate_loan_dataset(df)


def test_missing_values_are_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "loan_amount_npr"] = np.nan

    with pytest.raises(
        DatasetValidationError,
        match="missing or non-finite",
    ):

        validate_loan_dataset(df)


def test_duplicate_scenario_ids_are_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[1, "scenario_id"] = (
        df.loc[0, "scenario_id"]
    )

    with pytest.raises(
        DatasetValidationError,
        match="Duplicate scenario IDs",
    ):

        validate_loan_dataset(df)


def test_invalid_scenario_id_format_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "scenario_id"] = "INVALID-ID"

    with pytest.raises(
        DatasetValidationError,
        match="Invalid scenario ID format",
    ):

        validate_loan_dataset(df)


def test_empty_scenario_id_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "scenario_id"] = ""

    with pytest.raises(
        DatasetValidationError,
        match="cannot be empty",
    ):

        validate_loan_dataset(df)


# 3. Numeric data validation tests
def test_non_numeric_interest_rate_is_rejected(valid_dataset):

    df = valid_dataset.copy()

    df["annual_interest_rate_pct"] = (
        df["annual_interest_rate_pct"].astype(object)
    )

    df.loc[0, "annual_interest_rate_pct"] = "invalid"

    with pytest.raises(
        DatasetValidationError,
        match="must contain numeric values",
    ):

        validate_loan_dataset(df)


def test_infinite_numeric_value_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df["loan_amount_npr"] = df["loan_amount_npr"].astype(float)
    df.loc[0, "loan_amount_npr"] = np.inf

    with pytest.raises(
        DatasetValidationError,
        match="non-finite",
    ):

        validate_loan_dataset(df)


def test_boolean_numeric_value_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df["annual_interest_rate_pct"] = (
        df["annual_interest_rate_pct"].astype(object)
    )

    df.loc[0, "annual_interest_rate_pct"] = True

    with pytest.raises(
        DatasetValidationError,
        match="Boolean values",
    ):

        validate_loan_dataset(df)


# 4. Parameter range tests
def test_invalid_loan_amount_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "loan_amount_npr"] = 1000

    with pytest.raises(
        DatasetValidationError,
        match="Loan amounts",
    ):

        validate_loan_dataset(df)


def test_fractional_loan_amount_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df["loan_amount_npr"] = df["loan_amount_npr"].astype(float)
    df.loc[0, "loan_amount_npr"] = 50000.5

    with pytest.raises(
        DatasetValidationError,
        match="integer values",
    ):

        validate_loan_dataset(df)


def test_invalid_interest_rate_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "annual_interest_rate_pct"] = 25.0

    with pytest.raises(
        DatasetValidationError,
        match="interest rates",
    ):

        validate_loan_dataset(df)


def test_invalid_loan_tenure_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "tenure_months"] = 13

    with pytest.raises(
        DatasetValidationError,
        match="unsupported loan tenure",
    ):

        validate_loan_dataset(df)


def test_invalid_monthly_income_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "gross_monthly_income_npr"] = 1000

    with pytest.raises(
        DatasetValidationError,
        match="Monthly income",
    ):

        validate_loan_dataset(df)


def test_existing_debt_above_permitted_ratio_is_rejected(
    valid_dataset,
):
    df = valid_dataset.copy()

    income = df.loc[
        0,
        "gross_monthly_income_npr",
    ]

    df.loc[
        0,
        "existing_monthly_debt_npr",
    ] = income * 0.50

    with pytest.raises(
        DatasetValidationError,
        match="30%",
    ):

        validate_loan_dataset(df)


# 5. Financial calculation verification tests
def test_incorrect_emi_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "monthly_emi_npr"] += 100

    with pytest.raises(
        DatasetValidationError,
        match="Incorrect monthly_emi_npr",
    ):

        validate_loan_dataset(df)


def test_incorrect_total_repayment_is_rejected(
    valid_dataset,
):
    df = valid_dataset.copy()

    df.loc[0, "total_repayment_npr"] += 100

    with pytest.raises(
        DatasetValidationError,
        match="Incorrect total_repayment_npr",
    ):

        validate_loan_dataset(df)


def test_incorrect_total_interest_is_rejected(
    valid_dataset,
):
    df = valid_dataset.copy()

    df.loc[0, "total_interest_npr"] += 100

    with pytest.raises(
        DatasetValidationError,
        match="Incorrect total_interest_npr",
    ):

        validate_loan_dataset(df)


def test_incorrect_dti_is_rejected(valid_dataset):
    df = valid_dataset.copy()

    df.loc[0, "dti_pct"] += 10

    with pytest.raises(
        DatasetValidationError,
        match="Incorrect dti_pct",
    ):

        validate_loan_dataset(df)


# 6. Expected record count tests
def test_incorrect_expected_record_count_is_rejected(
    valid_dataset,
):
    with pytest.raises(
        DatasetValidationError,
        match="Expected 100 records",
    ):

        validate_loan_dataset(
            valid_dataset,
            expected_records=100,
        )


def test_invalid_expected_record_count_is_rejected(
    valid_dataset,
):
    with pytest.raises(
        DatasetValidationError,
        match="positive integer",
    ):

        validate_loan_dataset(
            valid_dataset,
            expected_records=0,
        )
