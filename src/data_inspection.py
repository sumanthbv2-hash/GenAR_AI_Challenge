import pandas as pd
from pathlib import Path

# Find the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Dataset location
DATA_FILE = PROJECT_ROOT / "data" / "Bisoprolol_icsr_sample_1068rows.xlsx"

# Load the Excel file
df = pd.read_excel(DATA_FILE)

# Basic dataset information
print("\n========== DATASET OVERVIEW ==========")
print(f"Rows: {df.shape[0]}")
print(f"Columns: {df.shape[1]}")

# Display column names
print("\n========== COLUMN NAMES ==========")
for i, column in enumerate(df.columns, start=1):
    print(f"{i}. {column}")

# Unique case count
if "safetyreportid" in df.columns:
    print("\n========== CASE INFORMATION ==========")
    print(f"Total rows: {len(df)}")
    print(f"Unique cases: {df['safetyreportid'].nunique()}")
    print(f"Rows with repeated case IDs: {df['safetyreportid'].duplicated().sum()}")

# Missing values
print("\n========== MISSING VALUES ==========")
missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)

for column, count in missing.items():
    print(f"{column}: {count}")

print("\n========== INSPECTION COMPLETE ==========")
# Investigate repeated case IDs
# Investigate repeated case IDs
print("\n========== REPEATED CASE INVESTIGATION ==========")

repeated_cases = df[df["safetyreportid"].duplicated(keep=False)].copy()

case_summary = (
    repeated_cases
    .groupby("safetyreportid")
    .agg(
        row_count=("safetyreportid", "size"),
        reactions=(
            "patient_reaction_reactionmeddrapt",
            lambda x: " | ".join(x.dropna().astype(str).unique())
        )
    )
    .reset_index()
)

print(f"Cases with multiple rows: {len(case_summary)}")

print("\nFirst 20 repeated cases:")
print(case_summary.head(20).to_string(index=False))