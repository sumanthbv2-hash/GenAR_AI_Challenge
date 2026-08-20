import json
import re
from pathlib import Path


# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "output"

EVIDENCE_FILE = OUTPUT_DIR / "evidence.json"

GENERATED_FILE = OUTPUT_DIR / "generated_sections.json"

VALIDATION_FILE = OUTPUT_DIR / "validation_report.json"


# ============================================================
# 2. LOAD JSON FILE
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
# 3. COLLECT APPROVED NUMBERS FROM EVIDENCE
# ============================================================

def collect_evidence_numbers(evidence):
    """
    Collect all approved numerical values from the evidence.

    Also extracts numbers from meaningful dictionary keys,
    such as:

        "65-74"
        "75-84"
        "85+"

    Metadata fields are ignored.
    """

    numbers = set()

    ignored_keys = {
        "calculation",
        "source_field",
        "unit",
        "purpose",
        "product",
        "report_type",
        "data_source"
    }

    def extract_values(obj):

        # ----------------------------------------------------
        # Dictionary
        # ----------------------------------------------------

        if isinstance(obj, dict):

            for key, value in obj.items():

                # Extract numbers from meaningful keys.
                #
                # Example:
                # "65-74" → 65, 74
                # "85+"   → 85

                if isinstance(key, str):

                    key_numbers = re.findall(
                        r"\d+(?:\.\d+)?",
                        key
                    )

                    for number in key_numbers:
                        numbers.add(number)

                # Skip descriptive metadata.
                if key in ignored_keys:
                    continue

                extract_values(value)

        # ----------------------------------------------------
        # List
        # ----------------------------------------------------

        elif isinstance(obj, list):

            for item in obj:
                extract_values(item)

        # ----------------------------------------------------
        # Numeric value
        # ----------------------------------------------------

        elif isinstance(obj, (int, float)):

            numbers.add(str(obj))

    extract_values(evidence)

    return numbers


# ============================================================
# 4. EXTRACT NUMBERS FROM GENERATED TEXT
# ============================================================

def extract_numbers(text):
    """
    Extract numerical values from generated text.

    ISO dates such as:

        2024-12-27

    are removed first so that 2024, 12, and 27 are not
    incorrectly treated as independent unsupported values.
    """

    # --------------------------------------------------------
    # Remove ISO dates
    # --------------------------------------------------------

    text_without_dates = re.sub(
        r"\b\d{4}-\d{2}-\d{2}\b",
        "",
        text
    )

    # --------------------------------------------------------
    # Extract remaining numbers
    # --------------------------------------------------------

    found = re.findall(
        r"\b\d+(?:\.\d+)?\b",
        text_without_dates
    )

    return set(found)


# ============================================================
# 5. NUMERICAL VALIDATION
# ============================================================

def validate_numbers(
    generated_text,
    evidence_numbers
):
    """
    Check whether numerical values in the generated text
    are supported by the evidence.
    """

    generated_numbers = extract_numbers(
        generated_text
    )

    unsupported_numbers = (
        generated_numbers - evidence_numbers
    )

    return {
        "generated_numbers": sorted(
            generated_numbers,
            key=lambda x: float(x)
        ),

        "unsupported_numbers": sorted(
            unsupported_numbers,
            key=lambda x: float(x)
        ),

        "passed": (
            len(unsupported_numbers) == 0
        )
    }


# ============================================================
# 6. CHECK UNSUPPORTED CLAIMS
# ============================================================

def check_unsupported_claims(text):
    """
    Detect potentially unsupported claims.

    The validator understands basic negation so that safe
    statements such as:

        "does not establish a confirmed safety signal"

    are NOT incorrectly flagged.
    """

    text_lower = text.lower()

    flags = []


    # ========================================================
    # CAUSALITY
    # ========================================================

    causality_patterns = [

        "bisoprolol caused",

        "bisoprolol causes",

        "caused by bisoprolol",

        "caused by the drug",

        "causes acute kidney injury",

        "causes kidney injury",

        "proves that bisoprolol",

        "confirmed that bisoprolol"
    ]

    for pattern in causality_patterns:

        if pattern in text_lower:

            flags.append({
                "type": "causality",

                "text": pattern,

                "reason": (
                    "The dataset does not "
                    "establish causality."
                )
            })


    # ========================================================
    # SAFETY SIGNAL
    # ========================================================

    signal_patterns = [

        "confirmed safety signal",

        "confirmed signal",

        "proven safety signal",

        "established safety signal"
    ]

    for pattern in signal_patterns:

        if pattern not in text_lower:
            continue

        # Find where the phrase occurs.
        start_index = text_lower.find(pattern)

        # Look at the text immediately before the phrase.
        context_start = max(
            0,
            start_index - 100
        )

        context = text_lower[
            context_start:start_index
        ]

        # ----------------------------------------------------
        # Safe negation phrases
        # ----------------------------------------------------

        negation_phrases = [

            "not",

            "does not",

            "do not",

            "cannot",

            "should not",

            "no",

            "without"
        ]

        is_negated = any(
            phrase in context
            for phrase in negation_phrases
        )

        # Only flag if the safety-signal claim
        # is NOT being negated.

        if not is_negated:

            flags.append({
                "type": "unsupported_signal",

                "text": pattern,

                "reason": (
                    "The dataset does not "
                    "establish a confirmed "
                    "safety signal."
                )
            })


    # ========================================================
    # INCIDENCE
    # ========================================================

    # We only flag actual incidence claims.
    #
    # Safe:
    # "should not be interpreted as incidence"
    #
    # Unsafe:
    # "incidence increased"

    unsafe_incidence_patterns = [

        "incidence increased",

        "incidence decreased",

        "incidence rose",

        "incidence fell",

        "incidence rate was",

        "incidence rate increased",

        "incidence rate decreased"
    ]

    for pattern in unsafe_incidence_patterns:

        if pattern in text_lower:

            flags.append({
                "type": "incidence",

                "text": pattern,

                "reason": (
                    "Reporting volume should "
                    "not be interpreted as "
                    "incidence."
                )
            })


    return flags


# ============================================================
# 7. REQUIRED SECTION CHECK
# ============================================================

def check_required_content(
    generated_sections
):
    """
    Ensure all required report sections were generated.
    """

    required_sections = [

        "narrative_summary",

        "case_analysis",

        "reaction_analysis",

        "trend_analysis",

        "alerts"
    ]

    missing = []

    for section in required_sections:

        if section not in generated_sections:

            missing.append(section)

    return {
        "missing_sections": missing,

        "passed": (
            len(missing) == 0
        )
    }


# ============================================================
# 8. VALIDATE COMPLETE REPORT
# ============================================================

def validate_report(
    evidence,
    generated
):
    """
    Validate every generated section against
    the approved evidence.
    """

    # --------------------------------------------------------
    # Collect approved numbers
    # --------------------------------------------------------

    evidence_numbers = (
        collect_evidence_numbers(
            evidence
        )
    )

    all_results = {}

    all_numbers_pass = True

    all_claims_pass = True


    # --------------------------------------------------------
    # Validate every section
    # --------------------------------------------------------

    for section_name, section_data in (
        generated.items()
    ):

        generated_text = section_data[
            "generated_text"
        ]


        # ----------------------------------------------------
        # Numerical validation
        # ----------------------------------------------------

        number_check = validate_numbers(
            generated_text,
            evidence_numbers
        )


        # ----------------------------------------------------
        # Unsupported claim validation
        # ----------------------------------------------------

        claim_flags = (
            check_unsupported_claims(
                generated_text
            )
        )


        # ----------------------------------------------------
        # Update overall flags
        # ----------------------------------------------------

        if not number_check["passed"]:

            all_numbers_pass = False


        if len(claim_flags) > 0:

            all_claims_pass = False


        # ----------------------------------------------------
        # Section status
        # ----------------------------------------------------

        section_pass = (

            number_check["passed"]

            and

            len(claim_flags) == 0
        )


        all_results[section_name] = {

            "numerical_validation": (
                number_check
            ),

            "unsupported_claims": (
                claim_flags
            ),

            "overall_section_status": (

                "PASS"

                if section_pass

                else "REVIEW"
            )
        }


    # ========================================================
    # REQUIRED SECTIONS
    # ========================================================

    section_check = (
        check_required_content(
            generated
        )
    )


    # ========================================================
    # OVERALL STATUS
    # ========================================================

    overall_pass = (

        all_numbers_pass

        and

        all_claims_pass

        and

        section_check["passed"]
    )


    # ========================================================
    # RETURN VALIDATION RESULT
    # ========================================================

    return {

        "validation_summary": {

            "overall_status": (

                "PASS"

                if overall_pass

                else "REVIEW"
            ),

            "numerical_grounding": (

                "PASS"

                if all_numbers_pass

                else "REVIEW"
            ),

            "unsupported_claim_check": (

                "PASS"

                if all_claims_pass

                else "REVIEW"
            ),

            "required_sections": (

                "PASS"

                if section_check["passed"]

                else "REVIEW"
            )
        },

        "section_validation": all_results,

        "required_section_check": section_check
    }


# ============================================================
# 9. SAVE VALIDATION REPORT
# ============================================================

def save_validation_report(
    validation
):
    """
    Save validation results as JSON.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        VALIDATION_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            validation,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"\nValidation report saved to:\n"
        f"{VALIDATION_FILE}"
    )


# ============================================================
# 10. MAIN PROGRAM
# ============================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("          GENAR VALIDATOR")
    print("==========================================")


    # --------------------------------------------------------
    # Load evidence
    # --------------------------------------------------------

    evidence = load_json(
        EVIDENCE_FILE
    )


    # --------------------------------------------------------
    # Load generated sections
    # --------------------------------------------------------

    generated = load_json(
        GENERATED_FILE
    )


    # --------------------------------------------------------
    # Validate report
    # --------------------------------------------------------

    validation = validate_report(
        evidence,
        generated
    )


    # --------------------------------------------------------
    # Save validation report
    # --------------------------------------------------------

    save_validation_report(
        validation
    )


    # --------------------------------------------------------
    # Display summary
    # --------------------------------------------------------

    summary = validation[
        "validation_summary"
    ]

    print("\nVALIDATION SUMMARY")
    print("------------------------------------------")

    print(
        "Overall status:",
        summary["overall_status"]
    )

    print(
        "Numerical grounding:",
        summary["numerical_grounding"]
    )

    print(
        "Unsupported claims:",
        summary["unsupported_claim_check"]
    )

    print(
        "Required sections:",
        summary["required_sections"]
    )


    # --------------------------------------------------------
    # Display individual section status
    # --------------------------------------------------------

    print("\nSECTION STATUS")
    print("------------------------------------------")

    for (
        section,
        result
    ) in validation[
        "section_validation"
    ].items():

        print(
            f"{section}: "
            f"{result['overall_section_status']}"
        )


    print("\n==========================================")
    print("          VALIDATION COMPLETE")
    print("==========================================")