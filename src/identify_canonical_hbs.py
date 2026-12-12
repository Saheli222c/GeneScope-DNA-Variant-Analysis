import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

df = pd.read_csv(INPUT)

# Canonical HbS variant
hbs = df[
    df["VariationID"] == 15333
].copy()

print("\n========== CANONICAL HbS VERIFICATION ==========")

if hbs.empty:
    print("Canonical HbS record not found.")
else:
    columns = [
        "VariationID",
        "VariantName",
        "ReferenceAllele",
        "AlternateAllele",
        "ReferenceSequence",
        "AlternateSequence",
        "EvidenceCategory",
        "SequenceValidation"
    ]

    print(hbs[columns].to_string(index=False))

    print("\nCanonical HbS records found:", len(hbs))