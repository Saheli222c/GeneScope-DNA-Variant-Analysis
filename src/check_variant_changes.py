import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

df = pd.read_csv(INPUT)

print("\n========== VARIANT CHANGE ANALYSIS ==========")

print("\nVariant type distribution:")
print(df["VariantType"].value_counts())

print("\nReference and alternate allele combinations:")

df["AlleleChange"] = (
    df["ReferenceAllele"].astype(str)
    + ">"
    + df["AlternateAllele"].astype(str)
)

print(df["AlleleChange"].value_counts())

print("\nEvidence category by variant type:")
print(
    pd.crosstab(
        df["VariantType"],
        df["EvidenceCategory"]
    )
)

print("\nCanonical HbS record:")
print(
    df[df["VariationID"] == 15333][
        [
            "VariationID",
            "VariantName",
            "ReferenceAllele",
            "AlternateAllele",
            "EvidenceCategory"
        ]
    ].to_string(index=False)
)

print("\nAnalysis completed.")