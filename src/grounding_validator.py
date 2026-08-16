import json
import re
from pathlib import Path


def load_evidence(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def extract_numeric_claims(report):
    """Extract numeric claims while ignoring Markdown headings."""

    claims = []

    for line_number, line in enumerate(
        report.splitlines(), start=1
    ):
        # Ignore Markdown headings such as:
        # ## 2. Demographic Summary
        if line.lstrip().startswith("#"):
            continue

        numbers = re.findall(
            r"\b\d[\d,.]*\b",
            line
        )

        for number in numbers:
            cleaned = number.replace(",", "")

            try:
                value = float(cleaned)

                if value.is_integer():
                    value = int(value)

                claims.append({
                    "line": line_number,
                    "value": value,
                    "text": line.strip(),
                })

            except ValueError:
                pass

    return claims


def collect_evidence_numbers(evidence):
    """Collect every explicit numeric value from the evidence."""

    numbers = set()

    def walk(value):

        if isinstance(value, dict):
            for item in value.values():
                walk(item)

        elif isinstance(value, list):
            for item in value:
                walk(item)

        elif isinstance(value, (int, float)):
            numbers.add(value)

    walk(evidence)

    return numbers


def validate_report(report, evidence):

    claims = extract_numeric_claims(report)

    evidence_numbers = collect_evidence_numbers(
        evidence
    )

    unsupported = []

    for claim in claims:

        if claim["value"] not in evidence_numbers:
            unsupported.append(claim)

    return {
        "total_numeric_claims": len(claims),
        "supported_numeric_claims": (
            len(claims) - len(unsupported)
        ),
        "unsupported_numeric_claims": unsupported,
        "grounded": len(unsupported) == 0,
    }


def save_validation(result, path):

    output_path = Path(path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=2
        )


if __name__ == "__main__":

    evidence = load_evidence(
        "version1/evidence.json"
    )

    report_path = Path(
        "version1/report_output.md"
    )

    if not report_path.exists():

        raise FileNotFoundError(
            "version1/report_output.md was not found."
        )

    report = report_path.read_text(
        encoding="utf-8"
    )

    result = validate_report(
        report,
        evidence
    )

    save_validation(
        result,
        "version1/validation_result.json"
    )

    print("\nGROUNDING VALIDATION")
    print("====================")

    print(
        f"Numeric claims: "
        f"{result['total_numeric_claims']}"
    )

    print(
        f"Supported: "
        f"{result['supported_numeric_claims']}"
    )

    print("\nUnsupported claims:")

    if result["unsupported_numeric_claims"]:

        for claim in result["unsupported_numeric_claims"]:

            print(
                f"  Line {claim['line']}: "
                f"{claim['value']} → "
                f"{claim['text']}"
            )

    else:

        print("  None")

    print(
        f"\nGrounded: "
        f"{result['grounded']}"
    )

    print(
        "\nSaved: "
        "version1/validation_result.json"
    )