
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

df = pd.read_csv(INPUT)

print("\n========== DATASET QUALITY REPORT ==========")

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate VariationIDs:", df["VariationID"].duplicated().sum())

print("\nReference sequence lengths:")
print(df["ReferenceLength"].value_counts().sort_index())

print("\nAlternate sequence lengths:")
print(df["AlternateLength"].value_counts().sort_index())

print("\nVariant type distribution:")
print(df["VariantType"].value_counts())

print("\nEvidence category distribution:")
print(df["EvidenceCategory"].value_counts())

print("\nSequence validation:")
print(df["SequenceValidation"].value_counts())

print("\nFirst 3 records:")
print(
    df[
        [
            "VariationID",
            "VariantType",
            "ReferenceLength",
            "AlternateLength",
            "EvidenceCategory"
        ]
    ].head(3).to_string(index=False)
)
