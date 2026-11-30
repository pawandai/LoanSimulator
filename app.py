from decimal import Decimal
from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

from loansimulator.calculator import (
    calculate_emi,
    calculate_dti,
    build_amortization_schedule,
)

from loansimulator.comparison import (
    LoanOffer,
    compare_loan_offers,
)

from loansimulator.validation import (
    validate_loan_dataset,
    DatasetValidationError,
)


# APPLICATION CONFIGURATION
PROJECT_ROOT = Path(__file__).resolve().parent

DATA_FILE = PROJECT_ROOT / "data" / "synthetic_loans.csv"

st.set_page_config(
    page_title="Loan Simulator",
    page_icon="$",
    layout="wide",
    initial_sidebar_state="expanded",
)


# HELPER FUNCTIONS
def format_npr(value: Decimal | int | float) -> str:
    amount = Decimal(str(value))

    return f"NPR {amount:,.2f}"


@st.cache_data(show_spinner="Loading and validating loan data...")
def load_validated_dataset(
    csv_content: bytes,
) -> pd.DataFrame:
    df = pd.read_csv(
        BytesIO(csv_content)
    )

    validate_loan_dataset(df)

    return df


# APPLICATION TABS
calculator_tab, comparison_tab, analytics_tab = st.tabs(
    [
        "Loan Calculator",
        "Loan Comparison",
        "Dataset Analytics",
    ]
)


# TAB 1: LOAN CALCULATOR
with calculator_tab:

    st.header("Calculate Your Loan")

    st.write(
        "Enter your loan and income details to "
        "calculate your repayment obligations."
    )

    with st.form("loan_calculator_form"):

        col1, col2 = st.columns(2)

        # LOAN INFORMATION
        with col1:

            st.subheader("Loan Information")

            principal = st.number_input(
                "Loan Amount (NPR)",
                min_value=50000,
                max_value=20000000,
                value=500000,
                step=10000,
                help="The original amount you want to borrow.",
            )

            annual_interest_rate = st.number_input(
                "Annual Interest Rate (%)",
                min_value=0.0,
                max_value=30.0,
                value=12.0,
                step=0.25,
                format="%.2f",
                help="Annual nominal interest rate.",
            )

            months = st.number_input(
                "Loan Duration (Months)",
                min_value=1,
                max_value=120,
                value=36,
                step=1,
                help="Total number of monthly installments.",
            )

        # FINANCIAL INFORMATION
        with col2:

            st.subheader("Income Information")

            gross_monthly_income = st.number_input(
                "Gross Monthly Income (NPR)",
                min_value=1,
                max_value=5000000,
                value=80000,
                step=1000,
                help="Your monthly income before deductions.",
            )

            existing_monthly_debt = st.number_input(
                "Existing Monthly Debt (NPR)",
                min_value=0,
                max_value=5000000,
                value=10000,
                step=1000,
                help="Your existing monthly debt payments.",
            )

        st.divider()

        submitted = st.form_submit_button(
            "Calculate Loan Repayment",
            type="primary",
            width="stretch",
        )

    # CALCULATE FINANCIAL RESULTS
    if submitted:
        try:
            # 1. Calculate monthly EMI.
            emi = calculate_emi(
                principal=principal,
                annual_rate_percent=annual_interest_rate,
                months=months,
            )

            # 2. Generate amortization schedule.
            schedule = build_amortization_schedule(
                principal=principal,
                annual_rate_percent=annual_interest_rate,
                months=months,
            )

            # 3. Calculate DTI.
            dti = calculate_dti(
                gross_monthly_income=gross_monthly_income,
                existing_monthly_debt=existing_monthly_debt,
                proposed_monthly_payment=emi,
            )

            # 4. Calculate total repayment.
            total_repayment = sum(
                (
                    row["payment"]
                    for row in schedule
                ),
                Decimal("0.00"),
            )

            # 5. Calculate total interest.
            total_interest = sum(
                (
                    row["interest"]
                    for row in schedule
                ),
                Decimal("0.00"),
            )

            # 6. Calculate monthly remaining gross income.
            remaining_income = (
                Decimal(gross_monthly_income)
                - Decimal(existing_monthly_debt)
                - emi
            )

        except (ValueError, ArithmeticError) as error:
            st.error(
                f"Unable to calculate loan: {error}"
            )

        else:
            st.success(
                "Loan calculations completed successfully."
            )

            # FINANCIAL SUMMARY
            st.divider()
            st.header("Loan Summary")

            metric1, metric2, metric3, metric4 = (
                st.columns(4)
            )

            metric1.metric(
                "Monthly EMI",
                format_npr(emi),
            )
            metric2.metric(
                "Total Repayment",
                format_npr(total_repayment),
            )
            metric3.metric(
                "Total Interest",
                format_npr(total_interest),
            )
            metric4.metric(
                "DTI",
                f"{dti:.2f}%",
            )

            st.divider()

            # DEBT OBLIGATIONS
            st.subheader("Monthly Debt Position")

            debt_col1, debt_col2, debt_col3 = (
                st.columns(3)
            )

            total_monthly_debt = (
                Decimal(existing_monthly_debt)
                + emi
            )

            debt_col1.metric(
                "Existing Monthly Debt",
                format_npr(existing_monthly_debt),
            )
            debt_col2.metric(
                "New Monthly EMI",
                format_npr(emi),
            )
            debt_col3.metric(
                "Total Monthly Debt Payments",
                format_npr(total_monthly_debt),
            )

            st.metric(
                "Gross Income Remaining After Debt Payments",
                format_npr(remaining_income),
            )

            if remaining_income < 0:
                st.warning(
                    "Your modeled monthly debt payments "
                    "exceed your gross monthly income."
                )

            
            # AMORTIZATION DATAFRAME
            st.divider()
            st.header("Repayment Breakdown")

            # Convert the schedule into a DataFrame.
            schedule_df = pd.DataFrame(schedule)

            # Convert Decimal values to float for display and compatibility with chart components.
            monetary_columns = [
                "payment",
                "principal_paid",
                "interest",
                "remaining_balance",
            ]

            for column in monetary_columns:
                schedule_df[column] = (
                    schedule_df[column].map(float)
                )

            # PRINCIPAL VS INTEREST CHART
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.subheader("Principal vs Interest")

                st.area_chart(
                    schedule_df,
                    x="month",
                    y=[
                        "principal_paid",
                        "interest",
                    ],
                    stack=True,
                    width="stretch",
                    height=350,
                    x_label="Month",
                    y_label="Amount (NPR)",
                    alt="Monthly principal and interest payments",
                )

                st.caption(
                    "Each month's installment is divided "
                    "between principal and interest."
                )

            # OUTSTANDING BALANCE CHART
            with chart_col2:
                st.subheader("Outstanding Loan Balance")

                st.line_chart(
                    schedule_df,
                    x="month",
                    y="remaining_balance",
                    width="stretch",
                    height=350,
                    x_label="Month",
                    y_label="Outstanding Balance (NPR)",
                    alt="Remaining loan balance over the repayment period",
                )

                st.caption(
                    "The remaining principal decreases "
                    "as monthly repayments are made."
                )

            # AMORTIZATION TABLE
            st.divider()

            st.subheader("Monthly Amortization Schedule")

            display_schedule = schedule_df.rename(
                columns={
                    "month": "Month",
                    "payment": "EMI (NPR)",
                    "principal_paid": "Principal Paid (NPR)",
                    "interest": "Interest (NPR)",
                    "remaining_balance": "Remaining Balance (NPR)",
                }
            )

            st.dataframe(
                display_schedule,
                width="stretch",
                hide_index=True,
                height=420,
            )



# TAB 2: LOAN COMPARISON
with comparison_tab:
    st.header("Compare Loan Offers")

    st.write(
        "Compare two loan offers for the same principal "
        "to understand their monthly installments "
        "and total interest costs."
    )

    st.info(
        "Both offers use the same loan amount. "
        "You can compare different interest rates "
        "and repayment durations."
    )

    # LOAN COMPARISON FORM
    with st.form("loan_comparison_form"):
        principal = st.number_input(
            "Loan Amount (NPR)",
            min_value=50000,
            max_value=20000000,
            value=500000,
            step=10000,
            key="comparison_principal",
        )

        offer_a_col, offer_b_col = st.columns(2)

        # OFFER A
        with offer_a_col:
            st.subheader("Loan Offer A")

            st.caption("First loan option")

            rate_a = st.number_input(
                "Annual Interest Rate (%)",
                min_value=0.0,
                max_value=30.0,
                value=12.0,
                step=0.25,
                format="%.2f",
                key="comparison_rate_a",
            )

            months_a = st.number_input(
                "Repayment Duration (Months)",
                min_value=1,
                max_value=120,
                value=36,
                step=1,
                key="comparison_months_a",
            )

        # OFFER B
        with offer_b_col:
            st.subheader("Loan Offer B")

            st.caption("Second loan option")

            rate_b = st.number_input(
                "Annual Interest Rate (%)",
                min_value=0.0,
                max_value=30.0,
                value=14.0,
                step=0.25,
                format="%.2f",
                key="comparison_rate_b",
            )

            months_b = st.number_input(
                "Repayment Duration (Months)",
                min_value=1,
                max_value=120,
                value=48,
                step=1,
                key="comparison_months_b",
            )

        st.divider()

        compare_submitted = st.form_submit_button(
            "Compare Loan Offers",
            type="primary",
            width="stretch",
        )

    # PROCESS COMPARISON
    if compare_submitted:
        try:
            offer_a = LoanOffer(
                name="Offer A",
                principal=principal,
                annual_rate_percent=rate_a,
                months=months_a,
            )

            offer_b = LoanOffer(
                name="Offer B",
                principal=principal,
                annual_rate_percent=rate_b,
                months=months_b,
            )

            comparison = compare_loan_offers(
                offer_a,
                offer_b,
            )

        except (ValueError, ArithmeticError) as error:
            st.error(
                f"Unable to compare loan offers: {error}"
            )

        else:
            # COMPARISON RESULTS
            st.divider()

            st.subheader("Comparison Results")

            result_a, result_b = st.columns(2)

            with result_a:
                st.markdown("### Offer A")

                st.metric(
                    "Monthly EMI",
                    format_npr(
                        comparison.offer_a.monthly_emi
                    ),
                )

                st.metric(
                    "Total Repayment",
                    format_npr(
                        comparison.offer_a.total_repayment
                    ),
                )

                st.metric(
                    "Total Interest",
                    format_npr(
                        comparison.offer_a.total_interest
                    ),
                )

            with result_b:
                st.markdown("### Offer B")

                st.metric(
                    "Monthly EMI",
                    format_npr(
                        comparison.offer_b.monthly_emi
                    ),
                )

                st.metric(
                    "Total Repayment",
                    format_npr(
                        comparison.offer_b.total_repayment
                    ),
                )

                st.metric(
                    "Total Interest",
                    format_npr(
                        comparison.offer_b.total_interest
                    ),
                )

            st.divider()

            # FINANCIAL DIFFERENCES
            st.subheader("Financial Differences")

            difference_col1, difference_col2 = (
                st.columns(2)
            )

            difference_col1.metric(
                "EMI Difference (B - A)",
                format_npr(
                    comparison.emi_difference
                ),
            )

            difference_col2.metric(
                "Interest Difference (B - A)",
                format_npr(
                    comparison.interest_difference
                ),
            )

            st.caption(
                "A negative difference means Offer B has a "
                "lower value than Offer A. A positive "
                "difference means Offer B has a higher value."
            )

            # LOWER INTEREST RESULT
            st.divider()

            st.subheader("Interest Cost Analysis")

            if comparison.lower_interest_offer:
                st.success(
                    f"{comparison.lower_interest_offer} "
                    "has the lower total scheduled interest."
                )

                st.metric(
                    "Potential Interest Savings",
                    format_npr(
                        comparison.interest_savings
                    ),
                    help=(
                        "Difference between the total "
                        "scheduled interest of both offers."
                    ),
                )

            else:
                st.info(
                    "Both loan offers have the same "
                    "total scheduled interest."
                )

            # COMPARISON DATAFRAME
            st.divider()

            st.subheader("Side-by-Side Comparison")

            comparison_df = pd.DataFrame({
                "Metric": [
                    "Principal (NPR)",
                    "Annual Interest Rate (%)",
                    "Tenure (Months)",
                    "Monthly EMI (NPR)",
                    "Total Interest (NPR)",
                    "Total Repayment (NPR)",
                ],

                "Offer A": [
                    float(comparison.offer_a.principal),
                    float(comparison.offer_a.annual_rate_percent),
                    comparison.offer_a.months,
                    float(comparison.offer_a.monthly_emi),
                    float(comparison.offer_a.total_interest),
                    float(comparison.offer_a.total_repayment),
                ],

                "Offer B": [
                    float(comparison.offer_b.principal),
                    float(comparison.offer_b.annual_rate_percent),
                    comparison.offer_b.months,
                    float(comparison.offer_b.monthly_emi),
                    float(comparison.offer_b.total_interest),
                    float(comparison.offer_b.total_repayment),
                ],
            })

            st.dataframe(
                comparison_df,
                width="stretch",
                hide_index=True,
            )

            # INTEREST COMPARISON CHART
            st.subheader("Total Interest Comparison")

            interest_chart = pd.DataFrame({
                "Offer": [
                    comparison.offer_a.name,
                    comparison.offer_b.name,
                ],

                "Total Interest (NPR)": [
                    float(comparison.offer_a.total_interest),
                    float(comparison.offer_b.total_interest),
                ],
            })

            st.bar_chart(
                interest_chart,
                x="Offer",
                y="Total Interest (NPR)",
                width="stretch",
                alt="Total scheduled interest comparison",
            )

            # EMI COMPARISON CHART
            st.subheader("Monthly EMI Comparison")

            emi_chart = pd.DataFrame({
                "Offer": [
                    comparison.offer_a.name,
                    comparison.offer_b.name,
                ],

                "Monthly EMI (NPR)": [
                    float(comparison.offer_a.monthly_emi),
                    float(comparison.offer_b.monthly_emi),
                ],
            })

            st.bar_chart(
                emi_chart,
                x="Offer",
                y="Monthly EMI (NPR)",
                width="stretch",
                alt="Monthly loan installment comparison",
            )

            # COMPARISON DISCLAIMER
            st.caption(
                "Comparison assumes fixed annual nominal rates "
                "and monthly reducing-balance repayments. "
                "Processing fees, insurance premiums, taxes, "
                "prepayment penalties and other additional "
                "charges are excluded. The lower-interest "
                "offer is not necessarily the best overall "
                "financial product."
            )



# TAB 3: DATASET ANALYTICS
with analytics_tab:
    st.header("Loan Dataset Analytics")

    st.write(
        "Explore the fictional loan scenarios generated "
        "by the LoanSimulator data-generation pipeline."
    )

    # LOAD AND VALIDATE DATASET
    if not DATA_FILE.exists():
        st.warning(
            "Dataset not found. "
            "Generate it by running:"
        )

        st.code(
            "python -m scripts.generate_data"
        )

    else:
        try:
            csv_content = DATA_FILE.read_bytes()

            df = load_validated_dataset(
                csv_content
            )

        except (
            OSError,
            ValueError,
            pd.errors.ParserError,
        ) as error:
            st.error(
                f"Unable to load or validate dataset: {error}"
            )

        else:
            st.success(
                "Dataset loaded and validated successfully."
            )

            # DATASET METRICS
            st.divider()

            st.subheader("Dataset Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Scenarios",
                f"{len(df):,}",
            )
            col2.metric(
                "Average Loan Amount",
                format_npr(
                    df["loan_amount_npr"].mean()
                ),
            )
            col3.metric(
                "Average Interest Rate",
                f"{df['annual_interest_rate_pct'].mean():.2f}%",
            )
            col4.metric(
                "Average DTI",
                f"{df['dti_pct'].mean():.2f}%",
            )

            st.divider()

            # LOAN TENURE DISTRIBUTION
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.subheader(
                    "Loan Tenure Distribution"
                )

                tenure_distribution = (
                    df["tenure_months"]
                    .value_counts()
                    .sort_index()
                    .rename_axis("tenure_months")
                    .reset_index(name="scenario_count")
                )

                st.bar_chart(
                    tenure_distribution,
                    x="tenure_months",
                    y="scenario_count",
                    width="stretch",
                    alt="Number of scenarios by loan tenure",
                )

            st.divider()

            # DATASET STATISTICS
            st.subheader("Descriptive Statistics")

            statistical_columns = [
                "loan_amount_npr",
                "annual_interest_rate_pct",
                "tenure_months",
                "gross_monthly_income_npr",
                "monthly_emi_npr",
                "total_interest_npr",
                "dti_pct",
            ]

            statistics = (
                df[statistical_columns]
                .describe()
                .round(2)
                .transpose()
            )

            st.dataframe(
                statistics,
                width="stretch",
            )

            st.divider()

            # DATASET PREVIEW
            st.subheader("Sample Loan Records")

            st.dataframe(
                df.head(20),
                width="stretch",
                hide_index=True,
            )

            st.caption(
                "Showing the first 20 records of "
                f"{len(df):,} loan scenarios."
            )
