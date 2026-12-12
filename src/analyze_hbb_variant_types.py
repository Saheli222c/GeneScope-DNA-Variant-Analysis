
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_coordinates.csv"
)

df = pd.read_csv(INPUT, dtype=str)

df["RefLength"] = df["ReferenceAlleleVCF"].str.len()
df["AltLength"] = df["AlternateAlleleVCF"].str.len()

def identify_type(row):
    ref = row["ReferenceAlleleVCF"]
    alt = row["AlternateAlleleVCF"]

    if len(ref) == 1 and len(alt) == 1:
        return "SNV"

    if len(ref) < len(alt):
        return "Insertion_or_Complex"

    if len(ref) > len(alt):
        return "Deletion_or_Complex"

    return "Complex_or_MNV"

df["VariantType"] = df.apply(identify_type, axis=1)

print("\n========== HBB VARIANT TYPE ANALYSIS ==========")

print(df["VariantType"].value_counts())

print("\n========== VARIANT DETAILS ==========")

print(
    df[
        [
            "VariationID",
            "Type",
            "PositionVCF",
            "ReferenceAlleleVCF",
            "AlternateAlleleVCF",
            "VariantType"
        ]
    ].to_string(index=False)
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_variant_type_analysis.csv"
)

df.to_csv(OUTPUT, index=False)

print("\nSaved:", OUTPUT)
