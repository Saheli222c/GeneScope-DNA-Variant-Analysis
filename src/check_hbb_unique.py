
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "HBB_unique_variants.csv"

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

print("Total unique HBB variants:", len(df))

print("\nClinical significance distribution:")
print(df["ClinicalSignificance"].value_counts().head(15))

print("\nFirst 20 unique HBB variants:")

columns = [
    "VariationID",
    "Name",
    "ClinicalSignificance",
    "ReviewStatus",
    "PhenotypeList"
]

print(df[columns].head(20).to_string(index=False))

# Save a compact review file
df[columns].to_csv(
    BASE_DIR / "dataset" / "processed" / "HBB_unique_review.csv",
    index=False
)

print("\nReview file saved successfully!")
