from pathlib import Path

from loansimulator.dataset import generate_loan_dataset

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"

OUTPUT_FILE = DATA_DIR / "synthetic_loans.csv"

N_RECORDS = 1000

RANDOM_SEED = 42


def main() -> None:
    # Generate synthetic records.
    df = generate_loan_dataset(
        n_records=N_RECORDS,
        seed=RANDOM_SEED,
    )

    # Create data directory if it doesn't exist.
    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Save the dataset.
    df.to_csv(
        OUTPUT_FILE,
        index=False,
        float_format="%.2f",
    )

    print("=" * 50)
    print("LoanLens synthetic dataset generated")
    print("=" * 50)

    print(f"Records generated: {len(df)}")

    print(
        f"Output location: "
        f"{OUTPUT_FILE.relative_to(PROJECT_ROOT)}"
    )

    print(f"Random seed: {RANDOM_SEED}")

    print("\nFirst five records:")

    print(
        df.head().to_string(index=False)
    )

    print("\nDataset dimensions:")

    print(df.shape)

    print("\nDataset information:")

    print(df.info())


if __name__ == "__main__":
    main()
