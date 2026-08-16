# System Architecture

## 1. Overview

This project implements a controlled AI-assisted pharmacovigilance pipeline for processing Individual Case Safety Reports (ICSRs) and generating a PADER-style safety summary.

The architecture separates deterministic data processing from generative AI. Numerical analysis is performed programmatically, while the LLM is used to transform verified evidence into a readable narrative.

A grounding validation step is then applied to the generated report to check whether its numerical claims are supported by the evidence package.

---

## 2. High-Level Architecture

```text
+-----------------------+
|    ICSR Dataset       |
|      Excel Input      |
+-----------+-----------+
            |
            v
+-----------------------+
|     Data Loader       |
|    pandas/openpyxl    |
+-----------+-----------+
            |
            v
+-----------------------+
|   Case Processing     |
|          +            |
| Deterministic        |
|     Analytics         |
+-----------+-----------+
            |
            v
+-----------------------+
|   Evidence Builder    |
|   Structured JSON     |
+-----------+-----------+
            |
            v
+-----------------------+
|   Controlled Prompt   |
|          +            |
|      Gemini LLM       |
+-----------+-----------+
            |
            v
+-----------------------+
|  PADER-Style Safety   |
|       Summary         |
+-----------+-----------+
            |
            v
+-----------------------+
| Grounding Validator   |
| Numerical Claim      |
|     Verification      |
+-----------+-----------+
            |
            v
+-----------------------+
|   Validation Result   |
| Grounded: True/False  |
+-----------------------+