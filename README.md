
# LoanSimulator

LoanSimulator is an interactive financial application that helps
users understand personal loan repayment obligations through
EMI calculations, amortization schedules, and loan offer comparisons.

It uses a custom-generated synthetic financial dataset to
demonstrate financial calculations, data engineering,
validation and analytics.

**Live Demo:** [Open LoanSimulator](https://loansimulator-pawan.streamlit.app/)

---

## Table of Contents

- [LoanSimulator](#loansimulator)
  - [Table of Contents](#table-of-contents)
  - [1. Problem Statement](#1-problem-statement)
  - [2. Key Features](#2-key-features)
    - [Loan Calculator](#loan-calculator)
    - [Loan Comparison](#loan-comparison)
    - [Synthetic Dataset Analytics](#synthetic-dataset-analytics)
    - [Data Validation](#data-validation)
  - [3. Screenshots](#3-screenshots)
    - [Loan Calculator](#loan-calculator-1)
    - [Loan Comparison](#loan-comparison-1)
    - [Dataset Analytics](#dataset-analytics)
  - [4. Technology Stack](#4-technology-stack)
  - [5. System Architecture](#5-system-architecture)
    - [Architecture Diagram](#architecture-diagram)
  - [6. Dataset Methodology](#6-dataset-methodology)
    - [Generation Configuration](#generation-configuration)
    - [Data Generation Process](#data-generation-process)
    - [Dataset Fields](#dataset-fields)
  - [7. Financial Methodology](#7-financial-methodology)
    - [Monthly Interest Rate](#monthly-interest-rate)
    - [Equated Monthly Installment](#equated-monthly-installment)
    - [Amortization](#amortization)
    - [Debt-to-Income Ratio](#debt-to-income-ratio)
    - [Monetary Precision](#monetary-precision)
  - [8. Installation](#8-installation)
    - [Prerequisites](#prerequisites)
    - [Clone the Repository](#clone-the-repository)
    - [Create a Virtual Environment](#create-a-virtual-environment)
    - [Install Dependencies](#install-dependencies)
  - [9. Generate the Dataset](#9-generate-the-dataset)
  - [10. Run the Application](#10-run-the-application)
  - [11. Automated Testing](#11-automated-testing)
  - [12. Continuous Integration](#12-continuous-integration)
  - [13. Project Structure](#13-project-structure)
  - [14. Potential Future Improvements](#14-potential-future-improvements)

## 1. Problem Statement

People considering personal loans may not fully understand
their monthly repayment obligations, total interest costs
or how additional debt may affect their income.

LoanSimulator addresses this problem by providing an interactive
simulator that calculates loan repayments and illustrates
the financial impact of different borrowing scenarios.

## 2. Key Features

### Loan Calculator
- Calculate monthly EMI.
- Calculate total scheduled repayment and interest.
- Generate monthly amortization schedules.
- Calculate debt-to-income ratio.
- Visualize monthly principal and interest payments.
- Track outstanding loan balance.
- Export amortization schedules as CSV.

### Loan Comparison
- Compare two offers with the same principal.
- Compare different annual interest rates and tenures.
- Calculate EMI differences.
- Compare total scheduled interest.
- Identify potential interest savings.
- Export comparison reports.

### Synthetic Dataset Analytics
- Generate 1,000 fictional loan scenarios.
- Explore loan amount and interest-rate distributions.
- Analyze loan tenures.
- View descriptive statistics.

### Data Validation
- Validate dataset structure and required columns.
- Detect missing and non-finite values.
- Check duplicate scenario IDs.
- Validate permitted parameter ranges.
- Recalculate and verify financial outputs.

## 3. Screenshots

### Loan Calculator

![Loan Calculator](docs/screenshots/loan-calculator.png)

### Loan Comparison

![Loan Comparison](docs/screenshots/loan-comparison.png)

### Dataset Analytics

![Dataset Analytics](docs/screenshots/dataset-analytics.png)

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive user interface |
| Pandas | Tabular data processing |
| NumPy | Synthetic data generation |
| Decimal | Monetary precision and rounding |
| pytest | Automated testing |
| Ruff | Python code-quality checks |
| Git | Version control |
| GitHub Actions | Continuous integration |

## 5. System Architecture

The application follows a modular architecture.

- Presentation layer: Streamlit interface.
- Financial layer: Loan calculation and comparison.
- Data layer: Synthetic dataset generation and validation.
- Testing layer: Automated tests and CI.

### Architecture Diagram

![Architecture Diagram](assets/architecture.png)

## 6. Dataset Methodology

LoanSimulator uses a custom-generated synthetic dataset.

### Generation Configuration

- Number of records: 1,000.
- Random seed: 42.
- Loan amount: NPR 50,000–2,000,000.
- Annual interest rate: 8%–18%.
- Loan duration: 12, 18, 24, 36, 48, 60, 72 and 84 months.
- Gross monthly income: NPR 25,000–250,000.
- Existing debt: 0%–30% of gross monthly income.

### Data Generation Process

1. Generate synthetic loan amounts using NumPy.
2. Generate annual interest rates.
3. Select loan tenures.
4. Generate gross monthly incomes.
5. Generate existing debt proportions.
6. Calculate EMI using the LoanSimulator financial engine.
7. Generate amortization schedules.
8. Calculate total interest and total repayment.
9. Calculate debt-to-income ratios.
10. Store the generated records in a Pandas DataFrame.
11. Validate the financial data.
12. Export the dataset to CSV.

### Dataset Fields

| Field | Description |
|---|---|
| scenario_id | Unique synthetic scenario identifier |
| loan_amount_npr | Original loan principal |
| annual_interest_rate_pct | Annual nominal interest rate |
| tenure_months | Repayment duration |
| gross_monthly_income_npr | Gross monthly income |
| existing_monthly_debt_npr | Existing monthly debt |
| monthly_emi_npr | Calculated monthly installment |
| total_repayment_npr | Total scheduled repayments |
| total_interest_npr | Total scheduled interest |
| dti_pct | Debt-to-income ratio |

## 7. Financial Methodology

LoanSimulator initially supports fixed-rate monthly
reducing-balance loan calculations.

### Monthly Interest Rate

Monthly interest rate is calculated as:

r = Annual Interest Rate / (100 × 12)

### Equated Monthly Installment

EMI = P × r × (1+r)^n / ((1+r)^n - 1)

Where:

- P = Principal.
- r = Monthly interest rate.
- n = Number of monthly installments.

For a zero-interest loan:

EMI = Principal / Number of installments.

### Amortization

Monthly interest is calculated on the remaining principal.

Principal repayment = EMI - Monthly Interest

Remaining balance = Previous balance - Principal repayment

### Debt-to-Income Ratio

DTI = ((Existing Monthly Debt + Proposed EMI)
       / Gross Monthly Income) × 100

### Monetary Precision

- Monetary values use Python Decimal.
- Monetary amounts are rounded to two decimal places.
- The final installment is adjusted to clear rounding residuals.
- Total interest and repayment use the actual amortization schedule.

## 8. Installation

### Prerequisites

- Python 3.11 or newer.
- Git.
- pip.

### Clone the Repository

```bash
git clone https://github.com/pawandai/LoanSimulator.git

cd LoanSimulator
```

### Create a Virtual Environment

macOS / Linux:

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Windows:

```bash
py -m venv .venv

.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

## 9. Generate the Dataset

```bash
python -m scripts.generate_data
```

The generated dataset is saved to:

`data/synthetic_loans.csv`

The generation pipeline validates the dataset before
exporting it.

## 10. Run the Application

```bash
streamlit run app.py
```

Open:

`http://localhost:8501`

## 11. Automated Testing

Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

Run all tests:

```bash
python -m pytest -v
```

Run code-quality checks:

```bash
python -m ruff check app.py loansimulator scripts tests
```

Compile Python files:

```bash
python -m compileall -q app.py loansimulator scripts tests
```

## 12. Continuous Integration

LoanSimulator uses GitHub Actions.

The workflow runs on pushes and pull requests
targeting the main branch.

Automated checks include:

- Python dependency installation.
- Ruff code-quality checks.
- Python syntax compilation.
- pytest execution.

The CI workflow checks Python 3.11, 3.12 and 3.13.

## 13. Project Structure

```text
loansimulator/
├── .github/
│   └── workflows/
│       └── ci.yml
├── loansimulator/
│   ├── __init__.py
│   ├── calculator.py
│   ├── comparison.py
│   ├── dataset.py
│   └── validation.py
├── scripts/
│   ├── __init__.py
│   └── generate_data.py
├── tests/
│   ├── test_calculator.py
│   ├── test_comparison.py
│   ├── test_dataset.py
├── data/
│   └── synthetic_loans.csv
├── docs/
│   └── screenshots/
├── app.py
├── .gitignore
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

## 14. Potential Future Improvements

Potential extensions include:

- AI finance assistant.
- REST API integration.
- Database-backed loan scenarios.