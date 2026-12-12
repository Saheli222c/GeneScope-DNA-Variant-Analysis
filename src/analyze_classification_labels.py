import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_classification_summary.csv"
)

df = pd.read_csv(INPUT)

print("\n========== CLASSIFICATION LABEL ANALYSIS ==========")

print("\nEvidence category distribution:")
print(df["EvidenceCategory"].value_counts())

print("\nVariant type by evidence category:")
print(
    pd.crosstab(
        df["VariantType"],
        df["EvidenceCategory"]
    )
)

print("\nCondition distribution:")
print(df["Conditions"].value_counts())

summary = (
    df.groupby(
        ["EvidenceCategory", "VariantType"]
    )
    .size()
    .reset_index(name="RecordCount")
)

summary.to_csv(OUTPUT, index=False)

print("\nSaved:", OUTPUT)
print("\nClassification summary completed.")