from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import pandas as pd

from loansimulator.calculator import (
    calculate_emi,
    build_amortization_schedule,
    calculate_dti,
)


CENT = Decimal("0.01")

# Simulation assumptions
MIN_LOAN_AMOUNT = 50_000
MAX_LOAN_AMOUNT = 2_000_000

MIN_INTEREST_RATE = 8.0
MAX_INTEREST_RATE = 18.0

AVAILABLE_TENURES = [
    12, 18, 24, 36, 48, 60, 72, 84
]

MIN_MONTHLY_INCOME = 25_000
MAX_MONTHLY_INCOME = 250_000

MAX_EXISTING_DEBT_RATIO = 0.30


def generate_loan_dataset(
    n_records: int = 1000,
    seed: int = 42,
) -> pd.DataFrame:
    
    # 1. Validate generator parameters

    if isinstance(n_records, bool) or not isinstance(
        n_records, int
    ):
        raise ValueError(
            "Number of records must be an integer."
        )

    if n_records <= 0:
        raise ValueError(
            "Number of records must be greater than zero."
        )

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError(
            "Random seed must be an integer."
        )

    # 2. Initialize reproducible random generator

    rng = np.random.default_rng(seed)

    # 3. Generate input variables

    loan_amounts = rng.integers(
        MIN_LOAN_AMOUNT,
        MAX_LOAN_AMOUNT + 1,
        size=n_records,
    )

    annual_interest_rates = np.round(
        rng.uniform(
            MIN_INTEREST_RATE,
            MAX_INTEREST_RATE,
            size=n_records,
        ),
        2,
    )

    tenures = rng.choice(
        AVAILABLE_TENURES,
        size=n_records,
    )

    monthly_incomes = rng.integers(
        MIN_MONTHLY_INCOME,
        MAX_MONTHLY_INCOME + 1,
        size=n_records,
    )

    existing_debt_ratios = rng.uniform(
        0.0,
        MAX_EXISTING_DEBT_RATIO,
        size=n_records,
    )

    # 4. Calculate financial outputs

    records = []

    for index in range(n_records):

        principal = int(loan_amounts[index])

        annual_rate = Decimal(
            str(float(annual_interest_rates[index]))
        )

        tenure = int(tenures[index])

        income = int(monthly_incomes[index])

        debt_ratio = Decimal(
            str(float(existing_debt_ratios[index]))
        )

        # Calculate existing monthly debt.
        existing_debt = (
            Decimal(income) * debt_ratio
        ).quantize(
            CENT,
            rounding=ROUND_HALF_UP,
        )

        # Calculate monthly EMI.
        emi = calculate_emi(
            principal=principal,
            annual_rate_percent=annual_rate,
            months=tenure,
        )

        # Generate actual repayment schedule.
        schedule = build_amortization_schedule(
            principal=principal,
            annual_rate_percent=annual_rate,
            months=tenure,
        )

        # Calculate actual total repayment.
        # This accounts for final installment adjustment.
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

        # Calculate DTI.
        dti = calculate_dti(
            gross_monthly_income=income,
            existing_monthly_debt=existing_debt,
            proposed_monthly_payment=emi,
        )

        # 5. Create dataset record

        records.append({
            "scenario_id": f"SYN-{index + 1:06d}",

            "loan_amount_npr": principal,

            "annual_interest_rate_pct": float(
                annual_rate
            ),

            "tenure_months": tenure,

            "gross_monthly_income_npr": income,

            "existing_monthly_debt_npr": float(
                existing_debt
            ),

            "monthly_emi_npr": float(emi),

            "total_repayment_npr": float(
                total_repayment
            ),

            "total_interest_npr": float(
                total_interest
            ),

            "dti_pct": float(dti),
        })

    # 6. Convert records into Pandas DataFrame
    df = pd.DataFrame.from_records(records)

    return df
