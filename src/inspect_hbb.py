
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "selected_variants.csv"
OUTPUT = BASE_DIR / "dataset" / "processed"

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

# Select records containing HBB
df["Gene_List"] = df["GeneSymbol"].fillna("").apply(
    lambda x: [g.strip() for g in x.split(";")]
)

hbb = df[
    df["Gene_List"].apply(lambda genes: "HBB" in genes)
].copy()

# Find relevant phenotype descriptions
phenotypes = hbb["PhenotypeList"].fillna("").str.lower()

sickle = hbb[
    phenotypes.str.contains(
        r"sickle|hemoglobin s|haemoglobin s|hbss|hbs disease",
        regex=True
    )
].copy()

thalassemia = hbb[
    phenotypes.str.contains(
        r"thalassemia|thalassaemia",
        regex=True
    )
].copy()

columns = [
    "VariationID",
    "Name",
    "ClinicalSignificance",
    "ReviewStatus",
    "PhenotypeList",
    "RCVaccession"
]

columns = [c for c in columns if c in hbb.columns]

print("\n========== HBB SUMMARY ==========")
print("Total HBB records:", len(hbb))
print("Sickle-related records:", len(sickle))
print("Thalassemia-related records:", len(thalassemia))

print("\n========== SICKLE CELL RECORDS ==========")
print(sickle[columns].head(20).to_string(index=False))

print("\n========== THALASSEMIA RECORDS ==========")
print(thalassemia[columns].head(20).to_string(index=False))

# Save audit files
sickle.to_csv(OUTPUT / "HBB_sickle_audit.csv", index=False)
thalassemia.to_csv(OUTPUT / "HBB_thalassemia_audit.csv", index=False)

print("\nAudit files successfully saved!")
