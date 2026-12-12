
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "selected_variants.csv"
OUTPUT = BASE_DIR / "dataset" / "processed"

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

# Split combined gene symbols and assign exact gene matches
genes = ["HBB", "HBA1", "HBA2", "CFTR"]

df["Gene_List"] = df["GeneSymbol"].fillna("").apply(
    lambda x: [g.strip() for g in x.replace(";", "|").split("|")]
)

print("\n========== CLASSIFICATION BY GENE ==========")

for gene in genes:

    gene_df = df[df["Gene_List"].apply(lambda x: gene in x)]

    print(f"\n{gene}")
    print("Total records:", len(gene_df))

    print(
        gene_df["ClinicalSignificance"]
        .value_counts()
        .to_string()
    )

    # Save gene-specific records
    gene_df.to_csv(
        OUTPUT / f"{gene}_variants.csv",
        index=False
    )

# Save a combined report
summary = (
    df.groupby(["ClinicalSignificance", "GeneSymbol"])
    .size()
    .reset_index(name="Record_Count")
)

summary.to_csv(
    OUTPUT / "classification_summary.csv",
    index=False
)

print("\n========== COMPLETED ==========")
print("Gene-specific files saved.")
print("Classification summary saved.")
