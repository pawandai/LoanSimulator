from pathlib import Path

from loansimulator.dataset import generate_loan_dataset
from loansimulator.validation import validate_loan_dataset

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"

OUTPUT_FILE = DATA_DIR / "synthetic_loans.csv"

N_RECORDS = 1000

RANDOM_SEED = 42

def main() -> None:
    # 1. Generate synthetic scenarios.
    df = generate_loan_dataset(
        n_records=N_RECORDS,
        seed=RANDOM_SEED,
    )

    # 2. Validate the generated dataset.
    validate_loan_dataset(
        df,
        expected_records=N_RECORDS,
    )

    print("Dataset validation: PASSED")

    # 3. Create the output directory.
    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # 4. Save only after successful validation.
    df.to_csv(
        OUTPUT_FILE,
        index=False,
        float_format="%.2f",
    )

    print("=" * 50)
    print("LoanSimulator synthetic dataset generated")
    print("=" * 50)

    print(f"Records generated: {len(df)}")

    print(f"Random seed: {RANDOM_SEED}")

    print(
        f"Output location: "
        f"{OUTPUT_FILE.relative_to(PROJECT_ROOT)}"
    )

    print("\nFirst five records:")

    print(
        df.head().to_string(index=False)
    )

    print("\nDataset dimensions:")

    print(df.shape)

    print("\nDataset summary:")

    print(df.describe().round(2).to_string())

if __name__ == "__main__":
    main()
