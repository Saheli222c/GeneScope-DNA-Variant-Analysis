
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "HBB_unique_variants.csv"
OUTPUT = BASE_DIR / "dataset" / "processed" / "HBB_sickle_candidates.csv"

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

# Search for specific sickle-related phenotype descriptions.
keywords = [
    "sickle cell",
    "hemoglobin s",
    "haemoglobin s",
    "hb ss disease",
    "sickle hemoglobin"
]

pattern = "|".join(keywords)

mask = df["PhenotypeList"].fillna("").str.contains(
    pattern,
    case=False,
    regex=True
)

candidates = df[mask].copy()

columns = [
    "VariationID",
    "Name",
    "ClinicalSignificance",
    "ReviewStatus",
    "PhenotypeList",
    "RCVaccession"
]

candidates[columns].to_csv(OUTPUT, index=False)

print("Total unique HBB variants:", len(df))
print("Sickle-related candidates:", len(candidates))

print("\n========== FIRST 30 CANDIDATES ==========")
print(candidates[columns].head(30).to_string(index=False))

print("\nSaved:", OUTPUT)
