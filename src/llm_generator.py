import json
from pathlib import Path


# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EVIDENCE_FILE = PROJECT_ROOT / "output" / "evidence.json"

PROMPTS_DIR = PROJECT_ROOT / "prompts"

OUTPUT_DIR = PROJECT_ROOT / "output"

GENERATED_FILE = OUTPUT_DIR / "generated_sections.json"


# ============================================================
# 2. LOAD EVIDENCE
# ============================================================

def load_evidence():
    """Load the verified evidence package."""

    with open(
        EVIDENCE_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


# ============================================================
# 3. LOAD PROMPT
# ============================================================

def load_prompt(prompt_name):
    """Load a prompt template from the prompts folder."""

    prompt_file = PROMPTS_DIR / prompt_name

    with open(
        prompt_file,
        "r",
        encoding="utf-8"
    ) as file:
        return file.read()


# ============================================================
# 4. INSERT EVIDENCE INTO PROMPT
# ============================================================

def create_prompt(prompt_template, evidence):
    """
    Replace {{EVIDENCE}} in the prompt with the
    verified evidence package.
    """

    evidence_text = json.dumps(
        evidence,
        indent=2,
        ensure_ascii=False
    )

    return prompt_template.replace(
        "{{EVIDENCE}}",
        evidence_text
    )


# ============================================================
# 5. LOCAL MOCK LLM
# ============================================================

def generate_local_section(section_name, evidence):
    """
    Free local generation layer.

    This is intentionally NOT presented as a real LLM.
    It generates a grounded draft directly from the
    verified evidence.

    A real LLM can replace this function later.
    """

    reporting = evidence["reporting_period"]

    case_summary = evidence["case_summary"]

    alert_summary = evidence["alert_summary"]

    demographics = evidence["demographics"]

    reactions = evidence["reaction_analysis"]

    outcomes = evidence["outcome_analysis"]

    trends = evidence["time_trend"]


    # --------------------------------------------------------
    # CASE ANALYSIS
    # --------------------------------------------------------

    if section_name == "case_analysis":

        total = case_summary["total_cases"]["value"]

        serious = case_summary["serious_cases"]["value"]

        non_serious = (
            case_summary["non_serious_cases"]["value"]
        )

        age = demographics["age_distribution"]["values"]

        sex = demographics["sex_distribution"]["values"]

        countries = (
            demographics["country_distribution"]["values"]
        )

        top_countries = list(
            countries.items()
        )[:5]

        country_text = ", ".join(
            f"{country} ({count})"
            for country, count
            in top_countries
        )

        return (
            f"During the reporting period from "
            f"{reporting['start']} to "
            f"{reporting['end']}, "
            f"{total} unique cases were identified. "
            f"Of these, {serious} were classified as "
            f"serious and {non_serious} were classified "
            f"as non-serious.\n\n"
            
            f"The age distribution was concentrated "
            f"primarily in the older age groups, with "
            f"{age.get('65-74', 0)} cases aged 65-74, "
            f"{age.get('75-84', 0)} cases aged 75-84, "
            f"and {age.get('85+', 0)} cases aged 85 "
            f"years or older. "
            f"Age was unknown for {age.get('Unknown', 0)} "
            f"cases.\n\n"

            f"The reported sex distribution consisted of "
            f"{sex.get('female', 0)} female cases and "
            f"{sex.get('male', 0)} male cases, with "
            f"{sex.get('Unknown', 0)} cases having "
            f"unknown sex. The five most frequently "
            f"represented countries of occurrence were "
            f"{country_text}."
        )


    # --------------------------------------------------------
    # REACTION ANALYSIS
    # --------------------------------------------------------

    if section_name == "reaction_analysis":

        top = reactions["top_reactions"]["values"]

        serious_top = (
            reactions["top_serious_reactions"]["values"]
        )

        top_text = ", ".join(
            f"{reaction} ({count})"
            for reaction, count
            in top.items()
        )

        serious_text = ", ".join(
            f"{reaction} ({count})"
            for reaction, count
            in serious_top.items()
        )

        return (
            "The most frequently reported reactions, "
            "expressed as reaction-level occurrences, "
            f"were {top_text}.\n\n"

            "Among records classified as serious, the "
            "most frequently reported reactions were "
            f"{serious_text}.\n\n"

            "These frequencies represent reaction-level "
            "occurrences and should not be interpreted "
            "as numbers of unique cases. The supplied "
            "dataset does not establish causality between "
            "Bisoprolol and the reported reactions."
        )


    # --------------------------------------------------------
    # TREND ANALYSIS
    # --------------------------------------------------------

    if section_name == "trend_analysis":

        monthly = trends["monthly_case_counts"]

        highest_month = max(
            monthly,
            key=monthly.get
        )

        lowest_month = min(
            monthly,
            key=monthly.get
        )

        return (
            f"The reporting period extended from "
            f"{reporting['start']} to "
            f"{reporting['end']}.\n\n"

            "Monthly case volume varied across the "
            "reporting period. The highest monthly "
            f"case count occurred in {highest_month}, "
            f"with {monthly[highest_month]} unique cases, "
            f"while the lowest occurred in "
            f"{lowest_month}, with "
            f"{monthly[lowest_month]} unique cases.\n\n"

            "Changes in reporting volume should not be "
            "interpreted as changes in drug risk or "
            "incidence based on this dataset alone."
        )


    # --------------------------------------------------------
    # ALERT ANALYSIS
    # --------------------------------------------------------

    if section_name == "alerts":

        alerts = alert_summary = alert_summary = evidence[
            "alert_summary"
        ]

        alert_count = alerts[
            "alert_cases"
        ]["value"]

        non_alert = alerts[
            "non_alert_cases"
        ]["value"]

        total = case_summary[
            "total_cases"
        ]["value"]

        return (
            f"Of the {total} unique cases identified "
            f"during the reporting period, {alert_count} "
            f"met the expedited criteria and "
            f"{non_alert} did not meet the expedited "
            f"criteria.\n\n"

            "Expedited status identifies cases meeting "
            "the supplied dataset criterion and should "
            "not by itself be interpreted as evidence "
            "of causality or a confirmed safety signal."
        )


    # --------------------------------------------------------
    # NARRATIVE SUMMARY
    # --------------------------------------------------------

    if section_name == "narrative_summary":

        total = case_summary[
            "total_cases"
        ]["value"]

        serious = case_summary[
            "serious_cases"
        ]["value"]

        alert_count = alert_summary[
            "alert_cases"
        ]["value"]

        top_reaction = next(
            iter(
                reactions[
                    "top_reactions"
                ]["values"]
            )
        )

        top_reaction_count = reactions[
            "top_reactions"
        ]["values"][top_reaction]

        return (
            f"During the reporting period from "
            f"{reporting['start']} to "
            f"{reporting['end']}, the supplied dataset "
            f"contained {total} unique cases. "
            f"{serious} cases were classified as serious "
            f"and {alert_count} cases met the supplied "
            f"expedited criteria.\n\n"

            f"The reported cases were predominantly "
            f"concentrated in older age groups. "
            f"The most frequently reported reaction was "
            f"{top_reaction}, with "
            f"{top_reaction_count} reaction-level "
            f"occurrences.\n\n"

            "Reaction and outcome frequencies represent "
            "recorded occurrences rather than unique "
            "patients. The available dataset does not "
            "provide sufficient information to determine "
            "expectedness, SOC-level classifications, "
            "causality, or history of regulatory actions."
        )


    return (
        f"No local generator is available for "
        f"section: {section_name}"
    )


# ============================================================
# 6. GENERATE ALL SECTIONS
# ============================================================

def generate_all_sections(evidence):

    sections = {

        "narrative_summary": (
            "narrative_summary.txt"
        ),

        "case_analysis": (
            "case_analysis.txt"
        ),

        "reaction_analysis": (
            "reaction_analysis.txt"
        ),

        "trend_analysis": (
            "trend_analysis.txt"
        ),

        "alerts": (
            "alerts.txt"
        )
    }


    generated = {}

    for section_name, prompt_file in sections.items():

        # Load the prompt.
        prompt_template = load_prompt(
            prompt_file
        )

        # Create the complete grounded prompt.
        grounded_prompt = create_prompt(
            prompt_template,
            evidence
        )

        # Generate local draft.
        generated_text = generate_local_section(
            section_name,
            evidence
        )

        generated[section_name] = {

            "prompt_file": prompt_file,

            "prompt_created": True,

            "generator": "local_grounded_generator",

            "generated_text": generated_text
        }


    return generated


# ============================================================
# 7. SAVE GENERATED SECTIONS
# ============================================================

def save_generated_sections(generated):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        GENERATED_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            generated,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"\nGenerated sections saved to:\n"
        f"{GENERATED_FILE}"
    )


# ============================================================
# 8. MAIN
# ============================================================

if __name__ == "__main__":

    print("\n==========================================")
    print("          GENAR LOCAL GENERATOR")
    print("==========================================")

    # Load verified evidence.
    evidence = load_evidence()

    # Generate grounded sections.
    generated = generate_all_sections(
        evidence
    )

    # Save results.
    save_generated_sections(
        generated
    )

    print("\nGenerated sections:")

    for section in generated:
        print(f"- {section}")

    print("\n==========================================")
    print("       GENERATION COMPLETE")
    print("==========================================")