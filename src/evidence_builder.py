import json
from pathlib import Path

from analysis_engine import load_data, analyze_dataset


# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "output"

EVIDENCE_FILE = OUTPUT_DIR / "evidence.json"


# ============================================================
# 2. BUILD EVIDENCE PACKAGE
# ============================================================

def build_evidence(results):
    """
    Convert deterministic analysis results into a
    structured evidence package for the LLM.

    The LLM should use this evidence package as its
    approved source of facts.
    """

    evidence = {

        "metadata": {
            "product": "Bisoprolol",
            "report_type": "PADER-style safety report",
            "data_source": "Provided ICSR dataset",
            "purpose": (
                "Approved deterministic facts for "
                "grounded narrative generation."
            )
        },

        # ----------------------------------------------------
        # REPORTING PERIOD
        # ----------------------------------------------------

        "reporting_period": {
            "start": results[
                "reporting_period"
            ]["start"],

            "end": results[
                "reporting_period"
            ]["end"]
        },

        # ----------------------------------------------------
        # CASE SUMMARY
        # ----------------------------------------------------

        "case_summary": {

            "total_cases": {
                "value": results[
                    "case_summary"
                ]["total_cases"],

                "unit": "unique cases",

                "source_field": "safetyreportid",

                "calculation": (
                    "Count of unique safetyreportid "
                    "values."
                )
            },

            "serious_cases": {
                "value": results[
                    "case_summary"
                ]["serious_cases"],

                "unit": "unique cases",

                "source_field": "serious",

                "calculation": (
                    "Count of unique cases classified "
                    "as serious."
                )
            },

            "non_serious_cases": {
                "value": results[
                    "case_summary"
                ]["non_serious_cases"],

                "unit": "unique cases",

                "source_field": "serious",

                "calculation": (
                    "Total unique cases minus serious "
                    "cases."
                )
            }
        },

        # ----------------------------------------------------
        # ALERT SUMMARY
        # ----------------------------------------------------

        "alert_summary": {

            "alert_cases": {
                "value": results[
                    "alert_summary"
                ]["alert_cases"],

                "unit": "unique cases",

                "source_field": (
                    "fulfillexpeditecriteria"
                ),

                "calculation": (
                    "Count of unique cases meeting "
                    "the expedited criteria."
                )
            },

            "non_alert_cases": {
                "value": results[
                    "alert_summary"
                ]["non_alert_cases"],

                "unit": "unique cases",

                "source_field": (
                    "fulfillexpeditecriteria"
                ),

                "calculation": (
                    "Total unique cases minus "
                    "alert cases."
                )
            }
        },

        # ----------------------------------------------------
        # DEMOGRAPHICS
        # ----------------------------------------------------

        "demographics": {

            "age_distribution": {
                "values": results[
                    "age_distribution"
                ],

                "unit": "unique cases",

                "source_field": (
                    "patient_patientonsetage"
                ),

                "calculation": (
                    "Unique cases grouped into "
                    "predefined age bands."
                )
            },

            "sex_distribution": {
                "values": results[
                    "sex_distribution"
                ],

                "unit": "unique cases",

                "source_field": (
                    "patient_patientsex"
                ),

                "calculation": (
                    "Unique cases grouped by "
                    "reported sex."
                )
            },

            "country_distribution": {
                "values": results[
                    "country_distribution"
                ],

                "unit": "unique cases",

                "source_field": "occurcountry",

                "calculation": (
                    "Unique cases grouped by "
                    "country of occurrence."
                )
            }
        },

        # ----------------------------------------------------
        # REACTION ANALYSIS
        # ----------------------------------------------------

        "reaction_analysis": {

            "top_reactions": {
                "values": results[
                    "top_reactions"
                ],

                "unit": (
                    "reaction-level occurrences"
                ),

                "source_field": (
                    "patient_reaction_"
                    "reactionmeddrapt"
                ),

                "calculation": (
                    "Comma-separated reaction "
                    "values were split and counted."
                )
            },

            "top_serious_reactions": {
                "values": results[
                    "top_serious_reactions"
                ],

                "unit": (
                    "reaction-level occurrences"
                ),

                "source_field": (
                    "patient_reaction_"
                    "reactionmeddrapt"
                ),

                "calculation": (
                    "Reactions from rows classified "
                    "as serious were split and counted."
                )
            }
        },

        # ----------------------------------------------------
        # OUTCOME ANALYSIS
        # ----------------------------------------------------

        "outcome_analysis": {

            "values": results[
                "outcome_distribution"
            ],

            "unit": (
                "reaction-level outcome occurrences"
            ),

            "source_field": (
                "patient_reaction_"
                "reactionoutcome"
            ),

            "calculation": (
                "Comma-separated outcome values "
                "were split and counted."
            )
        },

        # ----------------------------------------------------
        # TIME TREND
        # ----------------------------------------------------

        "time_trend": {

            "monthly_case_counts": results[
                "monthly_case_trend"
            ],

            "unit": "unique cases per month",

            "source_field": [
                "receivedate",
                "safetyreportid"
            ],

            "calculation": (
                "Unique safetyreportid values "
                "grouped by receivedate month."
            )
        },

        # ----------------------------------------------------
        # DATASET INFORMATION
        # ----------------------------------------------------

        "dataset_information": {
            "total_rows": results[
                "data_notes"
            ]["total_rows"],

            "unique_cases": results[
                "data_notes"
            ]["unique_cases"],

            "case_level_rule": results[
                "data_notes"
            ]["case_level_analysis"],

            "reaction_level_rule": results[
                "data_notes"
            ]["reaction_level_analysis"]
        },

        # ----------------------------------------------------
        # LIMITATIONS
        # ----------------------------------------------------

        "limitations": results[
            "limitations"
        ]
    }

    return evidence


# ============================================================
# 3. SAVE EVIDENCE AS JSON
# ============================================================

def save_evidence(evidence):
    """
    Save the evidence package as a JSON file.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        EVIDENCE_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            evidence,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"\nEvidence file created at:\n"
        f"{EVIDENCE_FILE}"
    )


# ============================================================
# 4. MAIN
# ============================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("          GENAR EVIDENCE BUILDER")
    print("==========================================")

    # Load original dataset
    df = load_data()

    # Run deterministic analysis
    results = analyze_dataset(df)

    # Build evidence package
    evidence = build_evidence(results)

    # Save evidence
    save_evidence(evidence)

    print("\nEvidence package contains:")
    print("- Reporting period")
    print("- Case summary")
    print("- Alert summary")
    print("- Demographics")
    print("- Reaction analysis")
    print("- Outcome analysis")
    print("- Monthly trends")
    print("- Dataset information")
    print("- Limitations")

    print("\n==========================================")
    print("       EVIDENCE BUILDING COMPLETE")
    print("==========================================")