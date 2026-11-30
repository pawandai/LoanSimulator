from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import numpy as np
import pandas as pd

from loansimulator.calculator import (
    calculate_emi,
    build_amortization_schedule,
    calculate_dti,
)


CENT = Decimal("0.01")

# Expected dataset schema.
REQUIRED_COLUMNS = (
    "scenario_id",
    "loan_amount_npr",
    "annual_interest_rate_pct",
    "tenure_months",
    "gross_monthly_income_npr",
    "existing_monthly_debt_npr",
    "monthly_emi_npr",
    "total_repayment_npr",
    "total_interest_npr",
    "dti_pct",
)

# Columns that must contain numeric values.
NUMERIC_COLUMNS = (
    "loan_amount_npr",
    "annual_interest_rate_pct",
    "tenure_months",
    "gross_monthly_income_npr",
    "existing_monthly_debt_npr",
    "monthly_emi_npr",
    "total_repayment_npr",
    "total_interest_npr",
    "dti_pct",
)

# Columns that must contain integer values.
INTEGER_COLUMNS = (
    "loan_amount_npr",
    "tenure_months",
    "gross_monthly_income_npr",
)

# Permitted simulation parameters.
ALLOWED_TENURES = (
    12, 18, 24, 36, 48, 60, 72, 84
)

MIN_LOAN_AMOUNT = 50_000
MAX_LOAN_AMOUNT = 2_000_000

MIN_INTEREST_RATE = 8.0
MAX_INTEREST_RATE = 18.0

MIN_MONTHLY_INCOME = 25_000
MAX_MONTHLY_INCOME = 250_000

MAX_EXISTING_DEBT_RATIO = 0.30


class DatasetValidationError(ValueError):
    """Raised when a loan dataset fails validation."""


def _convert_to_decimal(
    value,
    field_name: str,
    scenario_id: str,
) -> Decimal:
    try:
        result = Decimal(str(value))

    except (InvalidOperation, TypeError, ValueError) as exc:
        raise DatasetValidationError(
            f"Scenario {scenario_id}: "
            f"Invalid value in {field_name}."
        ) from exc

    if not result.is_finite():
        raise DatasetValidationError(
            f"Scenario {scenario_id}: "
            f"{field_name} must be finite."
        )

    return result


def _validate_required_columns(
    df: pd.DataFrame,
) -> None:
    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise DatasetValidationError(
            f"Missing required columns: {missing_columns}"
        )


def _validate_scenario_ids(
    df: pd.DataFrame,
) -> None:
    ids = df["scenario_id"].astype("string")

    if ids.isna().any():
        raise DatasetValidationError(
            "Scenario IDs cannot contain missing values."
        )

    if ids.str.strip().eq("").any():
        raise DatasetValidationError(
            "Scenario IDs cannot be empty."
        )

    if ids.duplicated().any():
        duplicates = ids[ids.duplicated()].tolist()

        raise DatasetValidationError(
            f"Duplicate scenario IDs found: {duplicates[:5]}"
        )

    # Expected synthetic ID format: SYN-000001.
    invalid_ids = ~ids.str.fullmatch(
        r"SYN-\d{6}",
        na=False,
    )

    if invalid_ids.any():
        examples = ids[invalid_ids].tolist()[:5]

        raise DatasetValidationError(
            f"Invalid scenario ID format: {examples}"
        )


def _validate_numeric_values(
    df: pd.DataFrame,
) -> dict[str, pd.Series]:
    numeric_data = {}

    for column in NUMERIC_COLUMNS:

        # Boolean values should not be treated as numbers.
        contains_boolean = df[column].map(
            lambda value: isinstance(
                value,
                (bool, np.bool_),
            )
        ).any()

        if contains_boolean:
            raise DatasetValidationError(
                f"Boolean values are not allowed in {column}."
            )

        try:
            values = pd.to_numeric(
                df[column],
                errors="raise",
            )

        except (TypeError, ValueError) as exc:
            raise DatasetValidationError(
                f"Column {column} must contain numeric values."
            ) from exc

        # Reject NaN and positive/negative infinity.
        array = values.to_numpy(dtype=np.float64)

        if not np.isfinite(array).all():
            raise DatasetValidationError(
                f"Column {column} contains missing or "
                "non-finite values."
            )

        numeric_data[column] = values

    return numeric_data


def _validate_integer_columns(
    numeric_data: dict[str, pd.Series],
) -> None:
    """Check that specified columns contain integer values."""

    for column in INTEGER_COLUMNS:

        values = numeric_data[column].to_numpy(
            dtype=np.float64
        )

        if not np.equal(
            values,
            np.floor(values),
        ).all():

            raise DatasetValidationError(
                f"Column {column} must contain integer values."
            )


def _validate_parameter_ranges(
    numeric_data: dict[str, pd.Series],
) -> None:
    loan_amount = numeric_data["loan_amount_npr"]

    interest_rate = numeric_data[
        "annual_interest_rate_pct"
    ]

    tenure = numeric_data["tenure_months"]

    income = numeric_data[
        "gross_monthly_income_npr"
    ]

    existing_debt = numeric_data[
        "existing_monthly_debt_npr"
    ]

    if not loan_amount.between(
        MIN_LOAN_AMOUNT,
        MAX_LOAN_AMOUNT,
    ).all():

        raise DatasetValidationError(
            "Loan amounts must be between "
            "NPR 50,000 and NPR 2,000,000."
        )

    if not interest_rate.between(
        MIN_INTEREST_RATE,
        MAX_INTEREST_RATE,
    ).all():

        raise DatasetValidationError(
            "Annual interest rates must be between 8% and 18%."
        )

    if not tenure.isin(ALLOWED_TENURES).all():

        raise DatasetValidationError(
            "Dataset contains an unsupported loan tenure."
        )

    if not income.between(
        MIN_MONTHLY_INCOME,
        MAX_MONTHLY_INCOME,
    ).all():

        raise DatasetValidationError(
            "Monthly income is outside the permitted range."
        )

    # Existing monthly debt must be nonnegative
    # and cannot exceed 30% of gross monthly income.
    maximum_debt = income * MAX_EXISTING_DEBT_RATIO

    if (
        (existing_debt < 0)
        | (existing_debt > maximum_debt)
    ).any():

        raise DatasetValidationError(
            "Existing monthly debt must be between zero "
            "and 30% of gross monthly income."
        )

    # Derived values must be nonnegative.
    for column in (
        "monthly_emi_npr",
        "total_repayment_npr",
        "total_interest_npr",
        "dti_pct",
    ):

        if (numeric_data[column] < 0).any():
            raise DatasetValidationError(
                f"Column {column} cannot contain negative values."
            )

    if (numeric_data["monthly_emi_npr"] <= 0).any():
        raise DatasetValidationError(
            "Monthly EMI must be greater than zero."
        )

    if (numeric_data["total_repayment_npr"] <= 0).any():
        raise DatasetValidationError(
            "Total repayment must be greater than zero."
        )


def _validate_financial_calculations(
    df: pd.DataFrame,
) -> None:
    for _, row in df.iterrows():

        scenario_id = str(row["scenario_id"])

        principal = int(row["loan_amount_npr"])

        annual_rate = _convert_to_decimal(
            row["annual_interest_rate_pct"],
            "annual_interest_rate_pct",
            scenario_id,
        )

        months = int(row["tenure_months"])

        income = int(
            row["gross_monthly_income_npr"]
        )

        existing_debt = _convert_to_decimal(
            row["existing_monthly_debt_npr"],
            "existing_monthly_debt_npr",
            scenario_id,
        )

        # Recalculate EMI.
        expected_emi = calculate_emi(
            principal,
            annual_rate,
            months,
        )

        # Recalculate the amortization schedule.
        schedule = build_amortization_schedule(
            principal,
            annual_rate,
            months,
        )

        expected_total_repayment = sum(
            (
                item["payment"]
                for item in schedule
            ),
            Decimal("0.00"),
        )

        expected_total_interest = sum(
            (
                item["interest"]
                for item in schedule
            ),
            Decimal("0.00"),
        )

        expected_dti = calculate_dti(
            gross_monthly_income=income,
            existing_monthly_debt=existing_debt,
            proposed_monthly_payment=expected_emi,
        )

        # Collect expected results.
        expected_values = {
            "monthly_emi_npr": expected_emi,
            "total_repayment_npr": expected_total_repayment,
            "total_interest_npr": expected_total_interest,
            "dti_pct": expected_dti,
        }

        # Compare stored and recalculated results.
        for field_name, expected_value in expected_values.items():

            actual_value = _convert_to_decimal(
                row[field_name],
                field_name,
                scenario_id,
            )

            rounded_actual = actual_value.quantize(
                CENT,
                rounding=ROUND_HALF_UP,
            )

            if actual_value != rounded_actual:
                raise DatasetValidationError(
                    f"Scenario {scenario_id}: "
                    f"{field_name} must have at most "
                    "two decimal places."
                )

            if rounded_actual != expected_value:

                raise DatasetValidationError(
                    f"Scenario {scenario_id}: "
                    f"Incorrect {field_name}. "
                    f"Expected {expected_value}, "
                    f"received {actual_value}."
                )


# Validate the complete loan dataset.
def validate_loan_dataset(
    df: pd.DataFrame,
    expected_records: int | None = None,
) -> None:

    if not isinstance(df, pd.DataFrame):
        raise DatasetValidationError(
            "Input must be a Pandas DataFrame."
        )

    if expected_records is not None:

        if (
            isinstance(expected_records, bool)
            or not isinstance(expected_records, int)
            or expected_records <= 0
        ):

            raise DatasetValidationError(
                "Expected record count must be a positive integer."
            )

    if df.empty:
        raise DatasetValidationError(
            "Dataset cannot be empty."
        )

    if (
        expected_records is not None
        and len(df) != expected_records
    ):

        raise DatasetValidationError(
            f"Expected {expected_records} records, "
            f"received {len(df)}."
        )

    # 1. Validate schema.
    _validate_required_columns(df)

    # 2. Validate scenario identifiers.
    _validate_scenario_ids(df)

    # 3. Validate numeric columns.
    numeric_data = _validate_numeric_values(df)

    # 4. Validate integer columns.
    _validate_integer_columns(numeric_data)

    # 5. Validate parameter ranges.
    _validate_parameter_ranges(numeric_data)

    # 6. Verify actual financial calculations.
    _validate_financial_calculations(df)
