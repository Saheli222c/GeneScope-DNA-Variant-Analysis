
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "selected_variants.csv"
OUTPUT = BASE_DIR / "dataset" / "processed"

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

# Define our selected diseases and their relevant genes
DISEASES = {
    "Sickle_Cell_Disease": {
        "genes": ["HBB"],
        "keywords": ["sickle cell"]
    },
    "Beta_Thalassemia": {
        "genes": ["HBB"],
        "keywords": ["beta-thalassemia", "beta thalassemia"]
    },
    "Cystic_Fibrosis": {
        "genes": ["CFTR"],
        "keywords": ["cystic fibrosis"]
    }
}

# Conservative clinical classification
def classify_variant(value):

    value = str(value).strip().lower()

    pathogenic = {
        "pathogenic",
        "likely pathogenic",
        "pathogenic/likely pathogenic"
    }

    benign = {
        "benign",
        "likely benign",
        "benign/likely benign"
    }

    if value in pathogenic:
        return "Pathogenic"

    if value in benign:
        return "Benign"

    return "Needs_Review"


# Split gene symbols
df["Gene_List"] = df["GeneSymbol"].fillna("").apply(
    lambda x: [g.strip() for g in x.split(";")]
)

# Classify clinical significance
df["ML_Label"] = df["ClinicalSignificance"].apply(
    classify_variant
)

# Identify disease-specific candidate records
for disease, config in DISEASES.items():

    print("\n================================")
    print("DISEASE:", disease)
    print("================================")

    gene_mask = df["Gene_List"].apply(
        lambda genes: any(g in genes for g in config["genes"])
    )

    phenotype_mask = df["PhenotypeList"].fillna("").str.lower().apply(
        lambda phenotype: any(
            keyword in phenotype
            for keyword in config["keywords"]
        )
    )

    candidates = df[gene_mask & phenotype_mask].copy()

    candidates.to_csv(
        OUTPUT / f"{disease}_candidates.csv",
        index=False
    )

    print("Total disease-associated candidates:", len(candidates))

    print("\nClinical classification:")
    print(candidates["ML_Label"].value_counts())

    # Save only clearly classified candidates
    training_candidates = candidates[
        candidates["ML_Label"].isin(["Pathogenic", "Benign"])
    ].copy()

    training_candidates.to_csv(
        OUTPUT / f"{disease}_review_candidates.csv",
        index=False
    )

    print("\nClearly classified candidate records:",
          len(training_candidates))

print("\nDisease candidate extraction completed!")
