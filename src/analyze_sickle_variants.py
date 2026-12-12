
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_specific_sickle_conditions.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_unique_variant_review.csv"
)

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

# Group records by unique ClinVar VariationID.
summary = (
    df.groupby(["VariationID", "VariantName"], dropna=False)
    .agg(
        RCV_Count=("RCVaccession", "nunique"),
        Conditions=("Condition", lambda x: " | ".join(sorted(set(x.dropna())))),
        Classifications=(
            "ClinicalSignificance",
            lambda x: " | ".join(sorted(set(x.dropna())))
        ),
        ReviewStatuses=(
            "ReviewStatus",
            lambda x: " | ".join(sorted(set(x.dropna())))
        )
    )
    .reset_index()
)

summary.to_csv(OUTPUT, index=False)

print("Total RCV records:", len(df))
print("Unique VariationIDs:", summary["VariationID"].nunique())

print("\n========== CLASSIFICATION COUNTS ==========")
print(df["ClinicalSignificance"].value_counts(dropna=False))

print("\n========== UNIQUE VARIANT REVIEW ==========")
print(summary.to_string(index=False))

print("\nSaved:", OUTPUT)
