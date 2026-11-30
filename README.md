
# LoanSimulator

## 1. Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- pytest

## 2. Project Structure

loanlens/
│
├── loanlens/
│   ├── __init__.py
│   ├── calculator.py
│   └── dataset.py
│
├── scripts/
│   ├── __init__.py
│   └── generate_data.py
│
├── tests/
│   └── test_calculator.py
│
├── data/
│   └── synthetic_loans.csv
│
├── .github/
│   └── workflows/
│
├── .gitignore
├── README.md
└── requirements.txt


## 3. Generating the Dataset

The dataset is generated using NumPy's random number
generator and processed using Pandas.

### Dataset Configuration

- Number of records: 1,000
- Random seed: 42
- Loan amounts: NPR 50,000–2,000,000
- Annual interest rates: 8%–18%
- Loan tenure: 12, 18, 24, 36, 48, 60, 72 and 84 months
- Gross monthly income: NPR 25,000–250,000
- Existing debt: 0%–30% of gross monthly income

### Data Generation Process

1. Generate fictional loan amounts.
2. Generate annual interest rates.
3. Select repayment durations.
4. Generate gross monthly incomes.
5. Generate existing debt proportions.
6. Calculate monthly EMI using the LoanLens financial engine.
7. Generate amortization schedules.
8. Calculate total interest and total repayment.
9. Calculate debt-to-income ratios.
10. Store the results in a Pandas DataFrame.
11. Export the dataset as CSV.

### Reproduce the Dataset

Install the project dependencies:

```bash
pip install -r requirements.txt
```

Generate the dataset:

```bash
python -m scripts.generate_data
```

The generated file is saved to:

`data/synthetic_loans.csv`



## 4. Dataset Validation

It includes an independent dataset validation
module to verify the integrity of generated financial data.

The validation process checks:

- Required dataset columns.
- Unique and correctly formatted scenario IDs.
- Missing and non-finite values.
- Numeric data types.
- Loan amount and income boundaries.
- Interest rate boundaries.
- Supported loan repayment durations.
- Existing monthly debt constraints.
- Correct EMI calculations.
- Correct total interest and repayment.
- Correct debt-to-income calculations.

Financial outputs are recalculated using the financial calculation engine and compared against
the values stored in the dataset.

The dataset generator performs validation before exporting
the generated records to CSV.

## 5. Automated Testing

It uses pytest for automated testing.

Run all the tests:

```bash
python -m pytest -v
```

Generate and validate the dataset:

```bash
python -m scripts.generate_data
```

## Running the Application

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate the synthetic dataset:

```bash
python -m scripts.generate_data
```

Run automated tests:

```bash
python -m pytest -v
```

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local application at:

`http://localhost:8501`

## Application Architecture

The Streamlit interface is separated from the
financial calculation and dataset-processing modules.

- `app.py`: User interface and dashboard.
- `loanlens/calculator.py`: Financial calculations.
- `loanlens/dataset.py`: Synthetic dataset generation.
- `loanlens/validation.py`: Dataset validation.
- `scripts/generate_data.py`: Dataset generation command.
- `tests/`: Automated tests.
- `data/`: Generated synthetic loan dataset.



## Loan Offer Comparison

LoanLens includes a loan comparison engine for comparing
two loan offers with the same principal amount.

Users can enter different annual interest rates and
repayment durations.

The comparison engine calculates:

- Monthly EMI for each offer.
- Total scheduled repayment.
- Total scheduled interest.
- Difference in monthly installments.
- Difference in total interest.
- Potential interest savings.

### Comparison Methodology

Both loan offers use:

- Fixed annual nominal interest rates.
- Monthly reducing-balance calculations.
- Monthly installments.

Both offers must have the same principal amount.

The offer with lower total scheduled interest is
identified as the lower-interest option.

The comparison excludes processing fees, insurance
premiums, taxes, prepayment charges and other
additional costs.

### Run Comparison Tests

```bash
python -m pytest tests/test_comparison.py -v
```

## Continuous Integration
It uses GitHub Actions to automatically verify
code quality and application correctness.

The CI workflow executes on:

- Every push to the repository.
- Pull requests targeting the main branch.
- Manual workflow execution.

### CI Pipeline

The automated workflow performs:

1. Repository checkout.
2. Python environment setup.
3. Dependency installation.
4. Ruff code-quality checks.
5. Python syntax compilation.
6. Complete pytest execution.
