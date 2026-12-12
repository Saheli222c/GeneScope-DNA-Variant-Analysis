import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_training_eligibility.csv"
)

df = pd.read_csv(INPUT)

candidates = df[
    df["TrainingEligibility"] == "REVIEW_CANDIDATE"
].copy()

columns = [
    "VariationID",
    "VariantName",
    "Conditions",
    "EvidenceCategory",
    "ReviewEvidence",
    "VariantType"
]

print("\n========== CANDIDATE CONDITION REVIEW ==========")

for _, row in candidates[columns].iterrows():
    print("\nVariationID:", row["VariationID"])
    print("Variant:", row["VariantName"])
    print("Conditions:", row["Conditions"])
    print("Evidence:", row["EvidenceCategory"])
    print("Review:", row["ReviewEvidence"])
    print("Type:", row["VariantType"])

print("\nTotal candidates:", len(candidates))