
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "selected_variants.csv"
OUTPUT = BASE_DIR / "dataset" / "processed"

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

# Keep HBB records
hbb = df[
    df["GeneSymbol"].fillna("").str.contains(
       r"(?:^|[;|])HBB(?:$|[;|])",
        regex=True
    )
].copy()

print("Original HBB records:", len(hbb))

# Count unique variants
unique = hbb.drop_duplicates(subset=["VariationID"]).copy()

print("Unique HBB variants:", len(unique))

# Check important sickle-cell variant
variant = unique[
    unique["VariationID"] == "15333"
]

print("\n========== IMPORTANT SICKLE VARIANT ==========")

if not variant.empty:
    print(
        variant[
            [
                "VariationID",
                "Name",
                "ClinicalSignificance",
                "ReviewStatus",
                "PhenotypeList",
                "RCVaccession"
            ]
        ].to_string(index=False)
    )

# Save unique HBB records
unique.to_csv(
    OUTPUT / "HBB_unique_variants.csv",
    index=False
)

print("\nUnique HBB dataset saved successfully!")
