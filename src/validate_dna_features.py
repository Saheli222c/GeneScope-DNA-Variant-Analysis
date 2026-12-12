import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_DNA_features.csv"
)

df = pd.read_csv(INPUT)

print("\n========== DNA FEATURE VALIDATION ==========")

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nMissing values:", df.isnull().sum().sum())

print("\nDuplicate VariationIDs:",
      df["VariationID"].duplicated().sum())

print("\nReference sequence length distribution:")
print(
    df["Reference_SequenceLength"]
    .value_counts()
    .sort_index()
)

print("\nAlternate sequence length distribution:")
print(
    df["Alternate_SequenceLength"]
    .value_counts()
    .sort_index()
)

print("\nReference GC content range:")
print(
    df["Reference_GC_Content"].min(),
    "to",
    df["Reference_GC_Content"].max()
)

print("\nAlternate GC content range:")
print(
    df["Alternate_GC_Content"].min(),
    "to",
    df["Alternate_GC_Content"].max()
)

print("\nFeature data types:")
print(df.dtypes)

print("\n========== VALIDATION COMPLETED ==========")