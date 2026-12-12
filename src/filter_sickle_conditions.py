
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_RCV_validated.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_specific_sickle_conditions.csv"
)

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

# Match specific sickle-cell condition names.
keywords = [
    "Hb SS disease",
    "sickle cell disease",
    "sickle-cell disease",
    "sickle cell anemia",
    "sickle cell anaemia",
    "sickle cell-hemoglobin",
    "sickle cell-hemoglobinopathy"
]

pattern = "|".join(keywords)

mask = df["Condition"].fillna("").str.contains(
    pattern,
    case=False,
    regex=True
)

result = df[mask].copy()

# Keep all relevant evidence for manual validation.
columns = [
    "VariationID",
    "VariantName",
    "RCVaccession",
    "Condition",
    "ClinicalSignificance",
    "ReviewStatus"
]

result = result[columns].drop_duplicates()

result.to_csv(OUTPUT, index=False)

print("\n========== SICKLE CONDITION REVIEW ==========")
print("Total RCV records:", len(df))
print("Sickle-related condition records:", len(result))

print("\nClassification distribution:")
print(result["ClinicalSignificance"].value_counts(dropna=False))

print("\nCondition distribution:")
print(result["Condition"].value_counts())

print("\nFirst 30 records:")
print(result.head(30).to_string(index=False))

print("\nSaved:", OUTPUT)
