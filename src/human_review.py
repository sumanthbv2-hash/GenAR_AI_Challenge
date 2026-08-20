import json
from pathlib import Path
from datetime import date


# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "output"

VALIDATION_FILE = OUTPUT_DIR / "validation_report.json"

REPORT_FILE = OUTPUT_DIR / "pader_report.md"

REVIEW_FILE = OUTPUT_DIR / "human_review.json"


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
# 3. ASK YES / NO
# ============================================================

def ask_yes_no(question):
    """
    Ask the reviewer a yes/no question.
    """

    while True:

        answer = input(
            f"{question} [y/n]: "
        ).strip().lower()

        if answer in ["y", "yes"]:
            return True

        if answer in ["n", "no"]:
            return False

        print(
            "Please enter y or n."
        )


# ============================================================
# 4. ASK REVIEW DECISION
# ============================================================

def ask_decision():
    """
    Ask the reviewer to approve the report or
    request changes.
    """

    while True:

        decision = input(
            "\nReview decision "
            "[APPROVED/CHANGES_REQUIRED]: "
        ).strip().upper()

        if decision == "APPROVED":
            return decision

        if decision == "CHANGES_REQUIRED":
            return decision

        print(
            "Please enter APPROVED or "
            "CHANGES_REQUIRED."
        )


# ============================================================
# 5. CREATE HUMAN REVIEW
# ============================================================

def perform_human_review(validation):
    """
    Collect human review information interactively.
    """

    validation_summary = validation[
        "validation_summary"
    ]

    validation_status = validation_summary[
        "overall_status"
    ]

    print("\n==========================================")
    print("           HUMAN REVIEW FORM")
    print("==========================================")

    print(
        f"\nAutomated validation status: "
        f"{validation_status}"
    )

    print(
        "\nThe automated validation has passed."
    )

    print(
        "The following sections must now be "
        "reviewed by a human."
    )


    # --------------------------------------------------------
    # Reviewer information
    # --------------------------------------------------------

    print("\nREVIEWER INFORMATION")
    print("------------------------------------------")

    reviewer = input(
        "Reviewer name: "
    ).strip()

    while not reviewer:

        print(
            "Reviewer name cannot be empty."
        )

        reviewer = input(
            "Reviewer name: "
        ).strip()


    review_date = str(
        date.today()
    )


    # --------------------------------------------------------
    # Section review
    # --------------------------------------------------------

    print("\nSECTION REVIEW")
    print("------------------------------------------")

    sections_reviewed = {}

    sections_reviewed[
        "narrative_summary"
    ] = ask_yes_no(
        "Review Narrative Summary?"
    )

    sections_reviewed[
        "case_analysis"
    ] = ask_yes_no(
        "Review Case Analysis?"
    )

    sections_reviewed[
        "reaction_analysis"
    ] = ask_yes_no(
        "Review Reaction Analysis?"
    )

    sections_reviewed[
        "trend_analysis"
    ] = ask_yes_no(
        "Review Trend Analysis?"
    )

    sections_reviewed[
        "alerts"
    ] = ask_yes_no(
        "Review Alert Analysis?"
    )

    sections_reviewed[
        "limitations"
    ] = ask_yes_no(
        "Review Data Limitations?"
    )


    # --------------------------------------------------------
    # Check whether every section was reviewed
    # --------------------------------------------------------

    all_sections_reviewed = all(
        sections_reviewed.values()
    )


    if not all_sections_reviewed:

        print(
            "\nWARNING:"
        )

        print(
            "Not all report sections were marked "
            "as reviewed."
        )

        print(
            "The final decision will therefore "
            "be recorded as CHANGES_REQUIRED."
        )

        decision = "CHANGES_REQUIRED"

    else:

        # ----------------------------------------------------
        # Ask final decision
        # ----------------------------------------------------

        decision = ask_decision()


    # --------------------------------------------------------
    # Comments
    # --------------------------------------------------------

    print("\nREVIEW COMMENTS")
    print("------------------------------------------")

    comments = input(
        "Enter review comments: "
    ).strip()


    if not comments:

        comments = (
            "No additional comments provided."
        )


    # --------------------------------------------------------
    # Final review status
    # --------------------------------------------------------

    review_status = "COMPLETED"


    # --------------------------------------------------------
    # Create review record
    # --------------------------------------------------------

    review_record = {

        "report": "pader_report.md",

        "automated_validation": {

            "status": validation_status,

            "numerical_grounding":
                validation_summary[
                    "numerical_grounding"
                ],

            "unsupported_claim_check":
                validation_summary[
                    "unsupported_claim_check"
                ],

            "required_sections":
                validation_summary[
                    "required_sections"
                ]
        },

        "review_status": review_status,

        "reviewer": reviewer,

        "review_date": review_date,

        "decision": decision,

        "comments": comments,

        "sections_reviewed": sections_reviewed
    }


    return review_record


# ============================================================
# 6. SAVE REVIEW RECORD
# ============================================================

def save_review_record(review_record):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        REVIEW_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            review_record,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"\nHuman review record saved to:\n"
        f"{REVIEW_FILE}"
    )


# ============================================================
# 7. DISPLAY FINAL RESULT
# ============================================================

def display_result(review_record):

    print("\n==========================================")
    print("          HUMAN REVIEW COMPLETE")
    print("==========================================")

    print(
        f"\nReviewer: "
        f"{review_record['reviewer']}"
    )

    print(
        f"Review date: "
        f"{review_record['review_date']}"
    )

    print(
        f"Decision: "
        f"{review_record['decision']}"
    )

    print(
        f"Review status: "
        f"{review_record['review_status']}"
    )

    print("\nSections reviewed:")

    for section, reviewed in (
        review_record[
            "sections_reviewed"
        ].items()
    ):

        status = (
            "REVIEWED"
            if reviewed
            else "NOT REVIEWED"
        )

        print(
            f"- {section}: {status}"
        )

    print(
        "\nFinalization status:"
    )

    if review_record[
        "decision"
    ] == "APPROVED":

        print(
            "APPROVED FOR FINALIZATION"
        )

    else:

        print(
            "CHANGES REQUIRED"
        )

    print("\n==========================================")


# ============================================================
# 8. MAIN
# ============================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("          GENAR HUMAN REVIEW")
    print("==========================================")


    # --------------------------------------------------------
    # Check validation file
    # --------------------------------------------------------

    if not VALIDATION_FILE.exists():

        print(
            "\nERROR: validation_report.json "
            "was not found."
        )

        print(
            "Run validator.py first."
        )

        raise SystemExit(1)


    # --------------------------------------------------------
    # Check report file
    # --------------------------------------------------------

    if not REPORT_FILE.exists():

        print(
            "\nERROR: pader_report.md "
            "was not found."
        )

        print(
            "Run report_generator.py first."
        )

        raise SystemExit(1)


    # --------------------------------------------------------
    # Load validation
    # --------------------------------------------------------

    validation = load_json(
        VALIDATION_FILE
    )


    validation_status = validation[
        "validation_summary"
    ]["overall_status"]


    # --------------------------------------------------------
    # Automated validation must pass
    # --------------------------------------------------------

    if validation_status != "PASS":

        print(
            "\nHUMAN REVIEW BLOCKED."
        )

        print(
            f"Automated validation status: "
            f"{validation_status}"
        )

        print(
            "\nFix validation issues before "
            "starting human review."
        )

        raise SystemExit(1)


    # --------------------------------------------------------
    # Perform interactive review
    # --------------------------------------------------------

    review_record = perform_human_review(
        validation
    )


    # --------------------------------------------------------
    # Save review
    # --------------------------------------------------------

    save_review_record(
        review_record
    )


    # --------------------------------------------------------
    # Display result
    # --------------------------------------------------------

    display_result(
        review_record
    )