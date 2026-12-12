
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "HBB_sickle_unique_variant_review.csv"

OUTPUT = BASE_DIR / "dataset" / "processed" / "HBB_sickle_evidence_report.csv"

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

def classify_evidence(value):
    value = str(value).lower()

    if "conflicting" in value:
        return "Conflicting"

    if "uncertain significance" in value:
        return "Uncertain significance"

    if "pathogenic/likely pathogenic" in value:
        return "Pathogenic/Likely pathogenic"

    if "likely pathogenic" in value:
        return "Likely pathogenic"

    if "pathogenic" in value:
        return "Pathogenic"

    if "likely benign" in value:
        return "Likely benign"

    if "benign" in value:
        return "Benign"

    return "Unclassified"

df["EvidenceCategory"] = df["Classifications"].apply(classify_evidence)

def review_strength(value):
    value = str(value).lower()

    if "conflicting classifications" in value:
        return "Conflicting review"

    if "multiple submitters, no conflicts" in value:
        return "Multiple submitters, no conflicts"

    if "single submitter" in value:
        return "Single submitter"

    return "No classification / other"

df["ReviewEvidence"] = df["ReviewStatuses"].apply(review_strength)

print("\n========== IMPROVED EVIDENCE REPORT ==========")

print("\nTotal unique variants:", len(df))

print("\nEvidence category:")
print(df["EvidenceCategory"].value_counts())

print("\nReview evidence:")
print(df["ReviewEvidence"].value_counts())

print("\nPathogenic and likely pathogenic records:")
print(
    df[
        df["EvidenceCategory"].isin([
            "Pathogenic",
            "Likely pathogenic",
            "Pathogenic/Likely pathogenic"
        ])
    ][
        ["VariationID", "VariantName", "Conditions",
         "EvidenceCategory", "ReviewEvidence"]
    ].to_string(index=False)
)

df.to_csv(OUTPUT, index=False)

print("\nReport saved:", OUTPUT)
