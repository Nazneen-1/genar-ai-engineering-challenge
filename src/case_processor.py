import pandas as pd


def build_case_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build one summary row per unique safety report.

    Multiple rows may belong to the same safety report because
    an ICSR can contain multiple reactions and/or drug records.
    """

    case_df = (
        df.groupby("safetyreportid", dropna=False)
        .agg(
            row_count=("safetyreportid", "size"),
            serious=("serious", "max"),
            expedited=("fulfillexpeditecriteria", "max"),
            sex=("patient_patientsex", "first"),
            age=("patient_patientonsetage", "first"),
            age_unit=("patient_patientonsetageunit", "first"),
        )
        .reset_index()
    )

    return case_df


def get_reaction_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Count reported reactions at the row/reaction level."""

    reaction_counts = (
        df["patient_reaction_reactionmeddrapt"]
        .dropna()
        .astype(str)
        .str.strip()
        .value_counts()
        .reset_index()
    )

    reaction_counts.columns = ["preferred_term", "occurrences"]

    return reaction_counts


def get_case_counts(case_df: pd.DataFrame) -> dict:
    """Calculate basic case-level statistics."""

    total_cases = len(case_df)

    serious_cases = (
        case_df["serious"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("serious")
        .sum()
    )

    expedited_cases = (
        case_df["expedited"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .sum()
    )

    return {
        "total_cases": int(total_cases),
        "serious_cases": int(serious_cases),
        "non_serious_cases": int(total_cases - serious_cases),
        "expedited_cases": int(expedited_cases),
    }


if __name__ == "__main__":
    from data_loader import load_dataset

    import sys

    if len(sys.argv) != 2:
        print("Usage:")
        print("  python src/case_processor.py <path-to-dataset>")
        raise SystemExit(1)

    df = load_dataset(sys.argv[1])

    case_df = build_case_summary(df)
    counts = get_case_counts(case_df)
    reactions = get_reaction_summary(df)

    print("\nCASE-LEVEL SUMMARY")
    print("------------------")

    for key, value in counts.items():
        print(f"{key}: {value:,}")

    print("\nTOP 15 REPORTED REACTIONS")
    print("-------------------------")
    print(reactions.head(15).to_string(index=False))

    print("\nROWS PER CASE")
    print("-------------")
    print(case_df["row_count"].value_counts().sort_index().to_string())