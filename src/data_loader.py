from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = [
    "safetyreportid",
    "serious",
    "patient_patientsex",
    "patient_patientonsetage",
    "patient_reaction_reactionmeddraversionpt",
    "patient_reaction_reactionmeddrapt",
    "patient_reaction_reactionoutcome",
]


def load_dataset(file_path: str) -> pd.DataFrame:
    """Load the ICSR dataset from CSV or Excel."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    elif path.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(path)
    else:
        raise ValueError(
            f"Unsupported file type: {path.suffix}. "
            "Use .csv, .xlsx, or .xls."
        )

    if df.empty:
        raise ValueError("The dataset is empty.")

    print(f"Loaded dataset: {path.name}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns):,}")
    print(f"Unique safety reports: {df['safetyreportid'].nunique():,}")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns:\n"
            + "\n".join(f"  - {column}" for column in missing_columns)
        )

    return df


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage:")
        print("  python src/data_loader.py <path-to-dataset>")
        raise SystemExit(1)

    load_dataset(sys.argv[1])