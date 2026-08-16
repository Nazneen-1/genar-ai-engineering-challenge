import json
from pathlib import Path

from analytics import calculate_analytics
from data_loader import load_dataset


def clean_value(value):
    """Convert pandas values into JSON-safe values."""
    if value is None:
        return None

    try:
        if value != value:  # NaN
            return None
    except Exception:
        pass

    return str(value).strip()


def top_values(df, column, limit=10):
    """Return the most common non-empty values for a column."""
    if column not in df.columns:
        return []

    values = (
        df[column]
        .dropna()
        .astype(str)
        .str.strip()
    )

    values = values[values != ""]

    counts = values.value_counts().head(limit)

    return [
        {
            "value": value,
            "occurrences": int(count),
        }
        for value, count in counts.items()
    ]


def build_evidence(df):
    """Build a structured, LLM-ready evidence package."""

    analytics = calculate_analytics(df)

    evidence = {
        "source": {
            "dataset": "Bisoprolol ICSR sample",
            "total_rows": int(len(df)),
            "unique_safety_reports": int(
                df["safetyreportid"].nunique()
            ),
        },

        "case_statistics": {
            "total_cases": analytics["total_cases"],
            "serious_cases": analytics["serious_cases"],
            "non_serious_cases": analytics["non_serious_cases"],
            "expedited_cases": analytics["expedited_cases"],
        },

        "demographics": {
            "sex_distribution": analytics["sex_distribution"],
            "age": {
    **analytics["age"],
    "missing_cases": (
        analytics["total_cases"]
        - analytics["age"]["count"]
    ),
},
        },

        "top_adverse_events": [
            {
                "preferred_term": reaction,
                "occurrences": count,
            }
            for reaction, count in analytics["top_reactions"].items()
        ],

        "additional_reporting_information": {
            "report_type": top_values(
                df, "reporttype"
            ),

            "country": top_values(
                df, "primarysource_reportercountry"
            ),

            "age_group": top_values(
                df, "patient_patientagegroup"
            ),

            "reaction_outcome": top_values(
                df, "patient_reaction_reactionoutcome"
            ),

            "drug_characterization": top_values(
                df, "drug_drugcharacterization"
            ),

            "indication": top_values(
                df, "drug_drugindicationmeddraversionpt"
            ),
        },

        "grounding_rules": [
            "Use only information contained in this evidence package.",
            "Do not invent numerical values.",
            "Do not invent patient details.",
            "Do not infer causality unless explicitly supported.",
            "Every numerical claim must match the evidence.",
            "If information is unavailable, state that it is unavailable.",
        ],
    }

    return evidence


def save_evidence(evidence, output_path):
    """Save evidence as formatted JSON."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            evidence,
            file,
            indent=2,
            ensure_ascii=False,
        )


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print(
            "Usage: python src/evidence_builder.py "
            "<path-to-dataset>"
        )
        raise SystemExit(1)

    df = load_dataset(sys.argv[1])

    evidence = build_evidence(df)

    save_evidence(
        evidence,
        "version1/evidence.json",
    )

    print("\nEvidence package updated:")
    print("version1/evidence.json")