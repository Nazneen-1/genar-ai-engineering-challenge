import json
import os
from pathlib import Path

from google import genai


def load_evidence(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_prompt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def generate_report(evidence: dict, prompt_template: str) -> str:
    prompt = prompt_template.replace(
        "{{EVIDENCE}}",
        json.dumps(evidence, indent=2, ensure_ascii=False)
    )

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt,
    )

    return response.text


def main():
    evidence = load_evidence("version1/evidence.json")
    prompt_template = load_prompt("prompts/report_prompt.txt")

    report = generate_report(evidence, prompt_template)

    output_path = Path("version1/report_output.md")
    output_path.write_text(report, encoding="utf-8")

    print(f"Report generated: {output_path}")


if __name__ == "__main__":
    main()