
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_unique_variant_review.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_quality_report.csv"
)

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

def classify_evidence(value):
    value = str(value).lower()

    if "conflicting" in value:
        return "Conflicting"

    if "uncertain significance" in value:
        return "Uncertain"

    if "likely benign" in value or value == "benign":
        return "Benign"

    if "pathogenic" in value:
        return "Pathogenic_candidate"

    return "Needs_manual_review"

df["EvidenceGroup"] = df["Classifications"].apply(classify_evidence)

print("\n========== QUALITY REPORT ==========")

print("Total unique variants:", len(df))

print("\nEvidence groups:")
print(df["EvidenceGroup"].value_counts())

print("\nReview status distribution:")
print(df["ReviewStatuses"].value_counts())

print("\nPathogenic candidates:")
print(
    df[df["EvidenceGroup"] == "Pathogenic_candidate"][
        ["VariationID", "VariantName", "Conditions", "Classifications"]
    ].to_string(index=False)
)

df.to_csv(OUTPUT, index=False)

print("\nQuality report saved:", OUTPUT)
