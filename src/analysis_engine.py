import pandas as pd
from pathlib import Path


# ============================================================
# 1. LOAD DATA
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "Bisoprolol_icsr_sample_1068rows.xlsx"
)


def load_data():
    """Load the Bisoprolol safety dataset."""

    return pd.read_excel(DATA_FILE)


# ============================================================
# 2. ANALYSIS FUNCTION
# ============================================================

def analyze_dataset(df):
    """
    Perform deterministic analysis on the safety dataset.

    Returns:
        Dictionary containing verified analysis results.
    """

    # --------------------------------------------------------
    # CASE-LEVEL DATA
    # --------------------------------------------------------

    case_df = df.drop_duplicates(
        subset="safetyreportid"
    ).copy()

    total_cases = case_df["safetyreportid"].nunique()

    serious_cases = (
        case_df["serious"]
        .astype(str)
        .str.lower()
        .eq("serious")
        .sum()
    )

    non_serious_cases = (
        total_cases - serious_cases
    )

    # --------------------------------------------------------
    # EXPEDITED / 15-DAY ALERTS
    # --------------------------------------------------------

    alert_cases = (
        case_df["fulfillexpeditecriteria"]
        .astype(str)
        .str.lower()
        .eq("yes")
        .sum()
    )

    non_alert_cases = (
        total_cases - alert_cases
    )

    # --------------------------------------------------------
    # AGE
    # --------------------------------------------------------

    case_df["age"] = pd.to_numeric(
        case_df["patient_patientonsetage"],
        errors="coerce"
    )

    def age_group(age):

        if pd.isna(age):
            return "Unknown"

        elif age < 18:
            return "<18"

        elif age < 30:
            return "18-29"

        elif age < 45:
            return "30-44"

        elif age < 65:
            return "45-64"

        elif age < 75:
            return "65-74"

        elif age < 85:
            return "75-84"

        else:
            return "85+"

    case_df["age_group"] = (
        case_df["age"].apply(age_group)
    )

    age_counts = (
        case_df["age_group"]
        .value_counts()
        .to_dict()
    )

    # --------------------------------------------------------
    # SEX
    # --------------------------------------------------------

    sex_counts = (
        case_df["patient_patientsex"]
        .fillna("Unknown")
        .astype(str)
        .replace("", "Unknown")
        .value_counts()
        .to_dict()
    )

    # --------------------------------------------------------
    # COUNTRY
    # --------------------------------------------------------

    country_counts = (
        case_df["occurcountry"]
        .fillna("Unknown")
        .astype(str)
        .replace("", "Unknown")
        .value_counts()
        .to_dict()
    )

    # --------------------------------------------------------
    # REACTIONS
    # --------------------------------------------------------

    reaction_series = (
        df["patient_reaction_reactionmeddrapt"]
        .dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    reaction_series = reaction_series[
        reaction_series != ""
    ]

    reaction_counts = (
        reaction_series
        .value_counts()
    )

    top_reactions = (
        reaction_counts
        .head(10)
        .to_dict()
    )

    # --------------------------------------------------------
    # SERIOUS REACTIONS
    # --------------------------------------------------------

    serious_rows = df[
        df["serious"]
        .astype(str)
        .str.lower()
        .eq("serious")
    ]

    serious_reaction_series = (
        serious_rows[
            "patient_reaction_reactionmeddrapt"
        ]
        .dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    serious_reaction_series = (
        serious_reaction_series[
            serious_reaction_series != ""
        ]
    )

    serious_reaction_counts = (
        serious_reaction_series
        .value_counts()
    )

    top_serious_reactions = (
        serious_reaction_counts
        .head(10)
        .to_dict()
    )

    # --------------------------------------------------------
    # OUTCOMES
    # --------------------------------------------------------

    outcome_series = (
        df["patient_reaction_reactionoutcome"]
        .dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    outcome_series = outcome_series[
        outcome_series != ""
    ]

    outcome_counts = (
        outcome_series
        .value_counts()
        .to_dict()
    )

    # --------------------------------------------------------
    # REPORTING PERIOD
    # --------------------------------------------------------

    df["receivedate_parsed"] = pd.to_datetime(
        df["receivedate"].astype(str),
        format="%Y%m%d",
        errors="coerce"
    )

    reporting_start = (
        df["receivedate_parsed"].min()
    )

    reporting_end = (
        df["receivedate_parsed"].max()
    )

    # --------------------------------------------------------
    # MONTHLY CASE TREND
    # --------------------------------------------------------

    monthly_cases = (
        df.dropna(
            subset=["receivedate_parsed"]
        )
        .assign(
            month=lambda x:
            x["receivedate_parsed"].dt.to_period("M")
        )
        .groupby("month")["safetyreportid"]
        .nunique()
        .sort_index()
    )

    monthly_cases = {
        str(month): int(count)
        for month, count
        in monthly_cases.items()
    }

    # --------------------------------------------------------
    # RETURN STRUCTURED RESULTS
    # --------------------------------------------------------

    results = {

        "reporting_period": {
            "start": reporting_start.strftime(
                "%Y-%m-%d"
            ),
            "end": reporting_end.strftime(
                "%Y-%m-%d"
            )
        },

        "case_summary": {
            "total_cases": int(total_cases),
            "serious_cases": int(serious_cases),
            "non_serious_cases": int(
                non_serious_cases
            )
        },

        "alert_summary": {
            "alert_cases": int(alert_cases),
            "non_alert_cases": int(
                non_alert_cases
            )
        },

        "age_distribution": {
            key: int(value)
            for key, value
            in age_counts.items()
        },

        "sex_distribution": {
            key: int(value)
            for key, value
            in sex_counts.items()
        },

        "country_distribution": {
            key: int(value)
            for key, value
            in country_counts.items()
        },

        "top_reactions": {
            key: int(value)
            for key, value
            in top_reactions.items()
        },

        "top_serious_reactions": {
            key: int(value)
            for key, value
            in top_serious_reactions.items()
        },

        "outcome_distribution": {
            key: int(value)
            for key, value
            in outcome_counts.items()
        },

        "monthly_case_trend": monthly_cases,

        "data_notes": {
            "total_rows": int(len(df)),
            "unique_cases": int(total_cases),
            "case_level_analysis": (
                "Case-level statistics use unique "
                "safetyreportid values."
            ),
            "reaction_level_analysis": (
                "Reaction and outcome frequencies "
                "are calculated after splitting "
                "comma-separated values."
            )
        },

        "limitations": [
            "SOC-level analysis is unavailable "
            "because SOC information was not "
            "provided in the dataset.",

            "Expectedness cannot be determined "
            "because product label/CCDS information "
            "was not provided.",

            "History of actions cannot be assessed "
            "because action-history information was "
            "not provided."
        ]
    }

    return results


# ============================================================
# 3. RUN ANALYSIS
# ============================================================

if __name__ == "__main__":

    df = load_data()

    results = analyze_dataset(df)

    print("\n==========================================")
    print("       GENAR SAFETY ANALYSIS ENGINE")
    print("==========================================")

    print("\nREPORTING PERIOD")
    print("------------------------------------------")
    print(
        f"Start: "
        f"{results['reporting_period']['start']}"
    )
    print(
        f"End: "
        f"{results['reporting_period']['end']}"
    )

    print("\nCASE ANALYSIS")
    print("------------------------------------------")

    print(
        f"Total cases: "
        f"{results['case_summary']['total_cases']}"
    )

    print(
        f"Serious cases: "
        f"{results['case_summary']['serious_cases']}"
    )

    print(
        f"Non-serious cases: "
        f"{results['case_summary']['non_serious_cases']}"
    )

    print("\nTOP REACTIONS")
    print("------------------------------------------")

    for reaction, count in (
        results["top_reactions"].items()
    ):
        print(f"{reaction}: {count}")

    print("\n==========================================")
    print("       ANALYSIS COMPLETE")
    print("==========================================")