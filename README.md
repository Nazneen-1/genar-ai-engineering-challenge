# GenAR AI Engineering Challenge

## Overview

This project implements an AI-assisted pharmacovigilance reporting pipeline for Individual Case Safety Reports (ICSRs).

The system processes an ICSR dataset, performs deterministic case-level analytics, creates a structured evidence package, generates a PADER-style safety summary using an LLM, and validates numerical claims in the generated report against the evidence package.

## Architecture

```text
ICSR Dataset
     |
     v
Data Loading
     |
     v
Case Processing & Deterministic Analytics
     |
     v
Structured Evidence Package
     |
     v
LLM Report Generation
     |
     v
PADER-Style Safety Report
     |
     v
Grounding Validation
     |
     v
Validation Result