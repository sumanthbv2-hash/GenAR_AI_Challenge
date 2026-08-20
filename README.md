# GenAR AI Challenge

## Grounded Pharmacovigilance Safety Analysis and PADER-Style Report Generation

## 1. Project Overview

This project demonstrates an automated and grounded workflow for
analyzing an Individual Case Safety Report (ICSR) dataset and
generating a PADER-style pharmacovigilance safety report.

The system separates deterministic data analysis from narrative
generation and includes automated validation and human review
before finalization.

The prototype uses the supplied Bisoprolol ICSR dataset.

---

## 2. Objective

The main objectives of the system are:

- Inspect and understand the supplied ICSR dataset.
- Perform deterministic safety analysis using Python.
- Build a structured evidence package from verified calculations.
- Generate grounded narrative sections.
- Validate generated content against approved evidence.
- Prevent unsupported numerical and safety-related claims.
- Include a human-in-the-loop review process.
- Produce a final PADER-style safety report.

---

## 3. System Architecture

The overall workflow is:

    ICSR Excel Dataset
            |
            v
    Data Inspection
            |
            v
    Deterministic Analysis
            |
            v
    Evidence Builder
            |
            v
       evidence.json
            |
            v
       Prompt Layer
            |
            v
    Local Grounded Generator
            |
            v
    generated_sections.json
            |
            v
        Validator
            |
        PASS / REVIEW
            |
            v
     Report Generator
            |
            v
       Human Review
            |
      APPROVED / CHANGES
            |
            v
     Final PADER Report

---

## 4. Project Structure

### data/

Contains the supplied ICSR dataset used for local development.

### src/

Contains the Python implementation:

- `data_inspection.py`
  - Inspects dataset dimensions, columns, missing values and
    case-level information.

- `analysis_engine.py`
  - Performs deterministic case, demographic, reaction, outcome,
    alert and time-trend analysis.

- `evidence_builder.py`
  - Converts deterministic analysis results into a structured
    evidence package.

- `llm_generator.py`
  - Loads evidence and prompt templates and produces grounded
    narrative drafts.
  - The current prototype uses a local grounded generator rather
    than a paid external LLM API.

- `validator.py`
  - Checks numerical grounding, unsupported claims and required
    sections.

- `human_review.py`
  - Provides an interactive human review and approval workflow.

- `report_generator.py`
  - Generates the final PADER-style report only after automated
    validation and human approval.

### prompts/

Contains section-specific prompt templates:

- `narrative_summary.txt`
- `case_analysis.txt`
- `reaction_analysis.txt`
- `trend_analysis.txt`
- `alerts.txt`

### output/

Contains generated intermediate and final artifacts.

### version1/

Reserved for future production/V1 implementation improvements.

---

## 5. Dataset

The supplied dataset contains:

- 1,068 rows
- 67 columns
- 1,024 unique safety cases

The analysis distinguishes between:

- Case-level statistics
- Reaction-level occurrences
- Outcome-level occurrences

This distinction is important because reaction and outcome
frequencies must not be incorrectly interpreted as numbers of
unique cases.

---

## 6. Deterministic Analysis

The analysis engine calculates:

- Reporting period
- Total unique cases
- Serious and non-serious cases
- Expedited/alert cases
- Age distribution
- Sex distribution
- Country distribution
- Top reactions
- Serious reactions
- Outcome frequencies
- Monthly case trends

The calculations are performed before narrative generation.

This ensures that the narrative generation layer does not determine
the underlying safety statistics.

---

## 7. Evidence Grounding

The evidence builder creates `evidence.json`.

Each important result contains information such as:

- Value
- Unit
- Source field
- Calculation method

For example:

    Total cases
        Value: 1024
        Unit: unique cases
        Source field: safetyreportid

This provides a structured source of approved facts for narrative
generation.

---

## 8. Grounded Generation

The current prototype does not require a paid external LLM API.

Instead, a local grounded generation layer produces narrative
sections using the verified evidence.

The architecture keeps the generation layer separate from the
analysis and validation layers so that an approved LLM can be
integrated later without changing the core evidence pipeline.

---

## 9. Prompt Engineering

Separate prompts are used for:

- Narrative summary
- Case analysis
- Reaction analysis
- Trend analysis
- Alert analysis

The prompts instruct the generator to:

- Use only supplied evidence.
- Avoid unsupported numbers.
- Distinguish cases from reaction occurrences.
- Avoid unsupported causality.
- Avoid unsupported safety-signal claims.
- Avoid unsupported SOC classifications.
- Avoid unsupported expectedness conclusions.
- Use a neutral pharmacovigilance tone.

---

## 10. Automated Validation

The validator performs several checks.

### Numerical grounding

Generated numerical values are compared against approved evidence.

### Unsupported claims

The system checks for unsupported claims involving:

- Causality
- Confirmed safety signals
- Incidence interpretation

### Required sections

The validator verifies that all expected report sections were
generated.

The current validation result is:

    Overall status: PASS
    Numerical grounding: PASS
    Unsupported claims: PASS
    Required sections: PASS

---

## 11. Human-in-the-Loop Review

Automated validation does not automatically approve the report.

The human review component records:

- Reviewer
- Review date
- Sections reviewed
- Decision
- Comments

The current prototype has completed human review and approval.

---

## 12. Data Limitations

The supplied dataset does not provide sufficient information for:

- SOC-level analysis
- Expectedness determination
- History of regulatory actions

These limitations are explicitly carried into the generated report.

---

## 13. Final Report

The final report is generated as:

    output/pader_report.md

The report contains:

1. Narrative Summary
2. Case Analysis
3. Serious / Expedited Analysis
4. Adverse Reaction Analysis
5. Time Trend Analysis
6. Data Limitations
7. Automated Validation
8. Human Review
9. Finalization Status

---

## 14. How to Run

Install the required Python dependencies:

    pip install pandas openpyxl

Run the components in the following order:

    python src/data_inspection.py

    python src/analysis_engine.py

    python src/evidence_builder.py

    python src/llm_generator.py

    python src/validator.py

    python src/human_review.py

    python src/report_generator.py

The final report will be created in:

    output/pader_report.md

---

## 15. Safety and Grounding Design

The system follows a layered approach:

    Deterministic calculations
            |
            v
    Structured evidence
            |
            v
    Grounded generation
            |
            v
    Automated validation
            |
            v
    Human review
            |
            v
    Finalization

This design reduces the risk of unsupported numerical statements,
unsupported causal interpretations and uncontrolled narrative
generation.

---

## 16. Future V1 Enhancements

A production-oriented implementation could include:

- Integration with an approved LLM provider.
- Structured LLM output.
- More sophisticated claim-to-evidence matching.
- MedDRA SOC classification when appropriate data is available.
- Product label/CCDS integration for expectedness assessment.
- Additional pharmacovigilance signal-detection methods.
- Persistent audit trails.
- Role-based reviewer access.
- PDF and DOCX report generation.
- Automated regression testing.
- Model evaluation and monitoring.

---

## 17. Important Notice

This project is a prototype demonstrating a grounded
pharmacovigilance reporting workflow.

It is not intended to replace qualified pharmacovigilance
professionals or regulatory review.

Final regulatory use would require appropriate validation,
qualified human oversight, applicable product information and
additional pharmacovigilance controls.