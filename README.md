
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
