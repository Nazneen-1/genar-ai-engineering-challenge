import pandas as pd


def calculate_analytics(df: pd.DataFrame) -> dict:
    """Calculate deterministic statistics from the ICSR dataset."""

    total_cases = df["safetyreportid"].nunique()

    serious_cases = (
        df.groupby("safetyreportid")["serious"]
        .first()
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("serious")
        .sum()
    )

    expedited_cases = (
        df.groupby("safetyreportid")["fulfillexpeditecriteria"]
        .first()
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .sum()
    )

    reaction_counts = (
        df["patient_reaction_reactionmeddrapt"]
        .dropna()
        .astype(str)
        .str.strip()
        .value_counts()
    )

    sex_counts = (
        df.groupby("safetyreportid")["patient_patientsex"]
        .first()
        .value_counts(dropna=False)
    )

    age_values = pd.to_numeric(
        df.groupby("safetyreportid")["patient_patientonsetage"]
        .first(),
        errors="coerce"
    ).dropna()

    return {
        "total_cases": int(total_cases),
        "serious_cases": int(serious_cases),
        "non_serious_cases": int(total_cases - serious_cases),
        "expedited_cases": int(expedited_cases),

        "top_reactions": reaction_counts.head(15).to_dict(),

        "sex_distribution": {
            str(key): int(value)
            for key, value in sex_counts.items()
        },

        "age": {
            "count": int(len(age_values)),
            "minimum": float(age_values.min()) if len(age_values) else None,
            "maximum": float(age_values.max()) if len(age_values) else None,
            "average": round(float(age_values.mean()), 2)
            if len(age_values) else None,
        },
    }


def print_analytics(analytics: dict) -> None:
    """Print analytics in a readable format."""

    print("\nDETERMINISTIC ANALYTICS")
    print("======================")

    print(f"Total cases: {analytics['total_cases']:,}")
    print(f"Serious cases: {analytics['serious_cases']:,}")
    print(f"Non-serious cases: {analytics['non_serious_cases']:,}")
    print(f"Expedited cases: {analytics['expedited_cases']:,}")

    print("\nTop reactions:")
    for reaction, count in analytics["top_reactions"].items():
        print(f"  {reaction}: {count}")

    print("\nSex distribution:")
    for sex, count in analytics["sex_distribution"].items():
        print(f"  {sex}: {count}")

    print("\nAge:")
    print(f"  Cases with age: {analytics['age']['count']:,}")
    print(f"  Minimum: {analytics['age']['minimum']}")
    print(f"  Maximum: {analytics['age']['maximum']}")
    print(f"  Average: {analytics['age']['average']}")


if __name__ == "__main__":
    import sys
    from data_loader import load_dataset

    if len(sys.argv) != 2:
        print("Usage:")
        print("  python src/analytics.py <path-to-dataset>")
        raise SystemExit(1)

    df = load_dataset(sys.argv[1])
    analytics = calculate_analytics(df)
    print_analytics(analytics)