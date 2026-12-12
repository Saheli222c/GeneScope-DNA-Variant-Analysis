
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FILE = BASE_DIR / "dataset" / "processed" / "selected_variants.csv"

print("Loading selected ClinVar dataset...")

df = pd.read_csv(FILE, dtype=str, low_memory=False)

print("\nTotal records:", len(df))

print("\nAvailable columns:")
print(df.columns.tolist())

# Gene distribution
print("\n========== GENE DISTRIBUTION ==========")
print(df["GeneSymbol"].value_counts().head(20))

# Clinical significance distribution
print("\n========== CLINICAL SIGNIFICANCE ==========")
print(df["ClinicalSignificance"].value_counts().head(20))

# Phenotype information
print("\n========== DISEASE ASSOCIATIONS ==========")
print(df["PhenotypeList"].dropna().head(15).to_string(index=False))

print("\nDataset analysis completed!")
