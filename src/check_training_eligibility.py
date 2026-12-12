import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_training_eligibility.csv"
)

df = pd.read_csv(INPUT)

# Identify evidence categories suitable for a preliminary
# high-confidence pathogenic-variant subset.
eligible_categories = [
    "Pathogenic",
    "Pathogenic/Likely pathogenic",
    "Likely pathogenic"
]

df["TrainingEligibility"] = df["EvidenceCategory"].apply(
    lambda x: "REVIEW_CANDIDATE"
    if x in eligible_categories
    else "EXCLUDE_FROM_INITIAL_TRAINING"
)

# Keep the original evidence category.
df.to_csv(OUTPUT, index=False)

print("\n========== TRAINING ELIGIBILITY REPORT ==========")

print("\nEligibility distribution:")
print(df["TrainingEligibility"].value_counts())

print("\nEvidence category by eligibility:")
print(
    pd.crosstab(
        df["EvidenceCategory"],
        df["TrainingEligibility"]
    )
)

print("\nImportant:")
print("REVIEW_CANDIDATE does not mean confirmed sickle-cell diagnosis.")
print("Condition-specific variant review is still required.")

print("\nSaved:", OUTPUT)