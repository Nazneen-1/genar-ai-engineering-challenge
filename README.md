# GenAR AI Engineering Challenge

## AI-Assisted Pharmacovigilance Safety Reporting

A controlled AI pipeline that processes ICSR (Individual Case Safety Report) data, builds verified evidence, generates a PADER-style safety summary using Gemini, and validates the generated report against the evidence.

---

## What I Built

The system follows a **deterministic-first, AI-second** approach:

```text
ICSR Excel Dataset
       ↓
Data Loading & Case Processing
       ↓
Deterministic Analytics
       ↓
Structured Evidence JSON
       ↓
Controlled Prompt + Evidence
       ↓
Gemini LLM
       ↓
PADER-Style Safety Report
       ↓
Grounding Validator
       ↓
Validation Result
```

The LLM does **not** calculate statistics from the raw dataset. Python performs the calculations first, and the LLM receives only the resulting evidence package.

---

## Architecture

```mermaid
flowchart TD
    A[ICSR Excel Dataset] --> B[Data Loader]
    B --> C[Case Processing]
    C --> D[Deterministic Analytics]
    D --> E[Evidence Builder]
    E --> F[evidence.json]
    F --> G[Controlled Prompt + Evidence]
    G --> H[Gemini LLM]
    H --> I[report_output.md]
    I --> J[Grounding Validator]
    F --> J
    J --> K[validation_result.json]
```

### Why this split?

Deterministic code is used for facts that must be reproducible, including case counts, demographics, and adverse-event frequencies.

The LLM is used only for narrative generation. This reduces the risk of hallucinated statistics, patient details, or unsupported clinical conclusions.

---

## Project Structure

```text
genar-ai-engineering-challenge/
│
├── prompts/
│   └── report_prompt.txt
│
├── src/
│   ├── analytics.py
│   ├── case_processor.py
│   ├── data_loader.py
│   ├── evidence_builder.py
│   ├── grounding_validator.py
│   └── llm_generator.py
│
├── version1/
│   ├── evidence.json
│   ├── report_output.md
│   └── validation_result.json
│
├── architecture.md
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Components

| Component                | Responsibility                           |
| ------------------------ | ----------------------------------------- |
| `data_loader.py`         | Loads and prepares the ICSR dataset      |
| `case_processor.py`      | Performs case-level processing           |
| `analytics.py`           | Calculates deterministic statistics      |
| `evidence_builder.py`    | Creates the structured evidence package  |
| `llm_generator.py`       | Generates the safety report using Gemini |
| `grounding_validator.py` | Checks numerical claims against evidence |
| `report_prompt.txt`      | Controlled LLM prompt                    |
| `evidence.json`          | Verified structured evidence             |
| `report_output.md`       | Generated PADER-style report             |
| `validation_result.json` | Grounding validation result              |

---

## Prompt and Grounding

The LLM is instructed to:

* Use only the supplied evidence
* Preserve numerical values exactly
* Never invent patient details or adverse events
* Avoid unsupported medical conclusions
* Avoid claiming causality unless explicitly supported
* State when information is unavailable
* Use professional, neutral pharmacovigilance language

The full prompt used by the system is available in `prompts/report_prompt.txt`. The core template is shown below:

```text
You are an AI assistant helping generate a pharmacovigilance safety report.
Your task is to write a concise PADER-style safety summary using ONLY the
evidence provided below.

STRICT RULES:
1. Use only information present in the evidence.
2. Do not invent patient details, medical conclusions, dates, statistics,
   causal relationships, or adverse events.
3. Do not change numerical values.
4. Do not infer facts that are not explicitly present.
5. If information is unavailable, state that it is not available in the
   provided evidence.
6. Do not claim that an adverse event was caused by bisoprolol unless the
   evidence explicitly establishes causality.
7. Write in professional, neutral pharmacovigilance language.
8. Every numerical statement must be directly supported by the evidence.

Generate the following sections:

# PADER-Style Safety Summary

## 1. Case Overview
Summarize the number of unique safety reports, serious cases,
non-serious cases, and expedited cases.

## 2. Demographic Summary
Summarize the available age and sex information.

## 3. Adverse Event Summary
Describe the most frequently reported adverse events using the exact
counts supplied in the evidence.

## 4. Safety Observations
Provide a neutral summary of the observed reporting patterns.
Do not make causal or clinical conclusions beyond the evidence.

## 5. Data Limitations
Clearly state important limitations of the supplied evidence, including
missing demographic information and the fact that the analysis is based
on the supplied dataset.

EVIDENCE:
{{EVIDENCE}}
```

The generated report is then checked against:

```text
version1/evidence.json
```

The validator specifically checks numerical claims and reports unsupported values.

---

## Validation

The final generated report produced:

```text
GROUNDING VALIDATION
====================
Numeric claims: 55
Supported: 55

Unsupported claims:
  None

Grounded: True
```

This means all numerical claims detected by the implemented validator were supported by the evidence package for this run.

> `Grounded: True` does not mean the report is automatically clinically or regulatorily approved; human review would still be required in a production pharmacovigilance workflow.

---

## Running the Project

> The dataset is not included in the repository. Provide the supplied ICSR Excel file when running the pipeline.

### 1. Install dependencies

```powershell
pip install -r requirements.txt
```

Requirements:

```text
pandas
openpyxl
google-genai
```

### 2. Configure Gemini API Key

PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

> Do not commit API keys to the repository.

### 3. Build the evidence package

```powershell
python src/evidence_builder.py <path-to-dataset.xlsx>
```

Example:

```powershell
python src/evidence_builder.py Bisoprolol_icsr_sample_1068rows.xlsx
```

This creates:

```text
version1/evidence.json
```

### 4. Generate the report

```powershell
python src/llm_generator.py
```

This creates:

```text
version1/report_output.md
```

### 5. Validate grounding

```powershell
python src/grounding_validator.py
```

This creates:

```text
version1/validation_result.json
```

---

## Outputs

Each pipeline run produces the following files:

```text
version1/
├── evidence.json
├── report_output.md
└── validation_result.json
```

---

## Sample Dataset Results

For the supplied Bisoprolol ICSR sample:

* **Total rows:** 1,068
* **Unique safety reports:** 1,024
* **Serious cases:** 1,023
* **Non-serious cases:** 1
* **Expedited cases:** 1,023
* **Cases with age data:** 941
* **Average age:** 70.08 years

Top reported reactions included:

| Preferred Term       | Occurrences |
| --------------------- | ----------: |
| Acute kidney injury   |          22 |
| Drug ineffective      |          12 |
| Cerebral haemorrhage  |           7 |
| Hyponatraemia         |           6 |
| Cholestasis           |           6 |
| Hypokalaemia          |           6 |
| Hepatic cytolysis     |           5 |
| Drug interaction      |           5 |
| Joint swelling        |           5 |
| Muscle spasms         |           4 |

---

## Evaluation at Scale

For a larger evaluation set, the pipeline can be evaluated using:

* Numerical claim support rate
* Unsupported claim rate
* Numerical mismatch rate
* Required-section compliance
* Evidence-grounding rate
* Human pharmacovigilance review

A batch evaluation could run the same pipeline across hundreds or thousands of evidence packages and aggregate these metrics.

Regression test cases can also be maintained to ensure that changes to the prompt or code do not introduce unsupported numerical claims.

---

## Limitations

* The analysis is limited to the supplied ICSR dataset.
* Missing demographic information is explicitly reported rather than inferred.
* The system does not independently establish causality between bisoprolol and reported adverse events.
* The current grounding validator focuses on numerical claims; semantic and clinical review require additional validation.
* The generated report is a PADER-style summary and is not intended to replace formal regulatory or pharmacovigilance review.
* Production use would require stronger semantic grounding, broader validation, monitoring, and human expert review.

---

## Design Principle

The central design principle is:

> **Calculate facts deterministically, generate language with AI, and validate the generated output against the evidence.**

This keeps the generative component controlled while preserving reproducibility and traceability of the underlying safety statistics.
