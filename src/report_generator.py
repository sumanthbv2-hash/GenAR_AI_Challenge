import json
from pathlib import Path


# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "output"

EVIDENCE_FILE = OUTPUT_DIR / "evidence.json"

GENERATED_FILE = OUTPUT_DIR / "generated_sections.json"

VALIDATION_FILE = OUTPUT_DIR / "validation_report.json"

HUMAN_REVIEW_FILE = OUTPUT_DIR / "human_review.json"

REPORT_FILE = OUTPUT_DIR / "pader_report.md"


# ============================================================
# 2. LOAD JSON
# ============================================================

def load_json(file_path):
    """Load a JSON file."""

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


# ============================================================
# 3. CHECK AUTOMATED VALIDATION
# ============================================================

def check_validation(validation):
    """
    Allow report generation only when all automated
    validation checks have passed.
    """

    summary = validation[
        "validation_summary"
    ]

    required_checks = [
        summary["overall_status"],
        summary["numerical_grounding"],
        summary["unsupported_claim_check"],
        summary["required_sections"]
    ]

    return all(
        status == "PASS"
        for status in required_checks
    )


# ============================================================
# 4. CHECK HUMAN REVIEW
# ============================================================

def check_human_review(human_review):
    """
    Check whether human review has been completed
    and approved.
    """

    return (
        human_review.get("review_status") == "COMPLETED"
        and
        human_review.get("decision") == "APPROVED"
    )


# ============================================================
# 5. FORMAT CASE SUMMARY
# ============================================================

def format_case_summary(evidence):

    case_summary = evidence["case_summary"]

    total = case_summary[
        "total_cases"
    ]["value"]

    serious = case_summary[
        "serious_cases"
    ]["value"]

    non_serious = case_summary[
        "non_serious_cases"
    ]["value"]

    return (
        f"- Total unique cases: **{total}**\n"
        f"- Serious cases: **{serious}**\n"
        f"- Non-serious cases: **{non_serious}**"
    )


# ============================================================
# 6. FORMAT ALERT SUMMARY
# ============================================================

def format_alert_summary(evidence):

    alerts = evidence["alert_summary"]

    alert_cases = alerts[
        "alert_cases"
    ]["value"]

    non_alert_cases = alerts[
        "non_alert_cases"
    ]["value"]

    return (
        f"- Cases meeting expedited criteria: "
        f"**{alert_cases}**\n"
        f"- Cases not meeting expedited criteria: "
        f"**{non_alert_cases}**"
    )


# ============================================================
# 7. FORMAT REACTION TABLE
# ============================================================

def format_reaction_table(evidence):

    reactions = evidence[
        "reaction_analysis"
    ]["top_reactions"]["values"]

    lines = []

    lines.append(
        "| Reaction | Occurrences |"
    )

    lines.append(
        "|---|---:|"
    )

    for reaction, count in reactions.items():

        lines.append(
            f"| {reaction} | {count} |"
        )

    return "\n".join(lines)


# ============================================================
# 8. FORMAT MONTHLY TREND TABLE
# ============================================================

def format_trend_table(evidence):

    monthly = evidence[
        "time_trend"
    ]["monthly_case_counts"]

    lines = []

    lines.append(
        "| Month | Unique Cases |"
    )

    lines.append(
        "|---|---:|"
    )

    for month, count in monthly.items():

        lines.append(
            f"| {month} | {count} |"
        )

    return "\n".join(lines)


# ============================================================
# 9. FORMAT LIMITATIONS
# ============================================================

def format_limitations(evidence):

    limitations = evidence[
        "limitations"
    ]

    lines = []

    for limitation in limitations:

        lines.append(
            f"- {limitation}"
        )

    return "\n".join(lines)


# ============================================================
# 10. BUILD FINAL REPORT
# ============================================================

def build_report(
    evidence,
    generated,
    validation,
    human_review
):

    reporting_period = evidence[
        "reporting_period"
    ]

    # --------------------------------------------------------
    # Generated sections
    # --------------------------------------------------------

    narrative = generated[
        "narrative_summary"
    ]["generated_text"]

    case_analysis = generated[
        "case_analysis"
    ]["generated_text"]

    reaction_analysis = generated[
        "reaction_analysis"
    ]["generated_text"]

    trend_analysis = generated[
        "trend_analysis"
    ]["generated_text"]

    alerts = generated[
        "alerts"
    ]["generated_text"]

    # --------------------------------------------------------
    # Human review information
    # --------------------------------------------------------

    reviewer = human_review.get(
        "reviewer",
        ""
    )

    review_date = human_review.get(
        "review_date",
        ""
    )

    decision = human_review.get(
        "decision",
        "PENDING"
    )

    comments = human_review.get(
        "comments",
        ""
    )

    if decision == "APPROVED":

        human_review_status = "APPROVED"

    elif decision == "CHANGES_REQUIRED":

        human_review_status = "CHANGES REQUIRED"

    else:

        human_review_status = "PENDING"

    # --------------------------------------------------------
    # Build report
    # --------------------------------------------------------

    report = f"""# PADER-Style Safety Report

## Product

**Bisoprolol**

## Reporting Period

**{reporting_period['start']} to {reporting_period['end']}**

---

# 1. Narrative Summary

{narrative}

---

# 2. Summary Analysis of Cases

## 2.1 Case Volume and Seriousness

{case_analysis}

### Case Summary

{format_case_summary(evidence)}

---

## 2.2 Serious / Expedited Case Analysis

{alerts}

### Expedited Case Summary

{format_alert_summary(evidence)}

---

# 3. Adverse Reaction Analysis

{reaction_analysis}

## 3.1 Most Frequently Reported Reactions

{format_reaction_table(evidence)}

> Reaction counts represent reaction-level occurrences and
> should not be interpreted as counts of unique cases.

---

# 4. Time Trend Analysis

{trend_analysis}

## 4.1 Monthly Case Volume

{format_trend_table(evidence)}

> Monthly values represent unique safety report cases
> grouped by reporting month. Reporting volume should not
> be interpreted as incidence or drug risk.

---

# 5. Data Limitations

{format_limitations(evidence)}

---

# 6. Automated Validation

The generated sections were evaluated using automated
validation checks for:

- Numerical grounding
- Unsupported-claim detection
- Required-section completeness

**Automated Validation Status: PASS**

---

# 7. Human Review

**Reviewer:** {reviewer}

**Review Date:** {review_date}

**Human Review Status: {human_review_status}**

**Decision:** {decision}

**Reviewer Comments:**

{comments}

---

# 8. Finalization Status

"""

    if decision == "APPROVED":

        report += (
            "**APPROVED FOR FINALIZATION**\n\n"
            "Automated validation passed and the "
            "human reviewer approved the report."
        )

    elif decision == "CHANGES_REQUIRED":

        report += (
            "**CHANGES REQUIRED**\n\n"
            "The report requires additional review "
            "before finalization."
        )

    else:

        report += (
            "**PENDING HUMAN REVIEW**\n\n"
            "The report must not be considered "
            "final until human review is completed."
        )

    report += """

---

## Important Notice

This prototype is intended to demonstrate a grounded
pharmacovigilance reporting workflow using the supplied
dataset.

The current implementation uses a local grounded
generation layer rather than an external paid LLM API.

Final regulatory use would require appropriate model
validation, qualified human review, applicable product
label/CCDS information, and additional pharmacovigilance
controls.
"""

    return report


# ============================================================
# 11. SAVE REPORT
# ============================================================

def save_report(report):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        REPORT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(report)

    print(
        f"\nFinal report saved to:\n"
        f"{REPORT_FILE}"
    )


# ============================================================
# 12. MAIN
# ============================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("        GENAR REPORT GENERATOR")
    print("==========================================")

    # --------------------------------------------------------
    # Check required files
    # --------------------------------------------------------

    required_files = [
        EVIDENCE_FILE,
        GENERATED_FILE,
        VALIDATION_FILE,
        HUMAN_REVIEW_FILE
    ]

    for file_path in required_files:

        if not file_path.exists():

            print(
                f"\nERROR: Required file not found:\n"
                f"{file_path}"
            )

            raise SystemExit(1)

    # --------------------------------------------------------
    # Load files
    # --------------------------------------------------------

    evidence = load_json(
        EVIDENCE_FILE
    )

    generated = load_json(
        GENERATED_FILE
    )

    validation = load_json(
        VALIDATION_FILE
    )

    human_review = load_json(
        HUMAN_REVIEW_FILE
    )

    # --------------------------------------------------------
    # Automated validation check
    # --------------------------------------------------------

    if not check_validation(validation):

        print(
            "\nREPORT GENERATION STOPPED."
        )

        print(
            "Automated validation has not passed."
        )

        print(
            "Fix validation issues first."
        )

        raise SystemExit(1)

    print(
        "\nAutomated validation: PASS"
    )

    # --------------------------------------------------------
    # Human review check
    # --------------------------------------------------------

    if not check_human_review(human_review):

        print(
            "\nREPORT GENERATION STOPPED."
        )

        print(
            "Human review has not been completed "
            "and approved."
        )

        print(
            f"Current review status: "
            f"{human_review.get('review_status')}"
        )

        print(
            f"Current decision: "
            f"{human_review.get('decision')}"
        )

        raise SystemExit(1)

    print(
        "Human review: APPROVED"
    )

    # --------------------------------------------------------
    # Build report
    # --------------------------------------------------------

    report = build_report(
        evidence,
        generated,
        validation,
        human_review
    )

    # --------------------------------------------------------
    # Save report
    # --------------------------------------------------------

    save_report(
        report
    )

    print("\nReport sections included:")

    print("- Narrative Summary")
    print("- Case Analysis")
    print("- Serious / Expedited Analysis")
    print("- Adverse Reaction Analysis")
    print("- Time Trend Analysis")
    print("- Data Limitations")
    print("- Automated Validation")
    print("- Human Review")
    print("- Finalization Status")

    print("\n==========================================")
    print("       REPORT GENERATION COMPLETE")
    print("==========================================") 