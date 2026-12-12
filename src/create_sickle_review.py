
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "dataset" / "processed" / "HBB_RCV_extracted.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "dataset" / "processed" / "HBB_sickle_condition_review.csv"
)

df = pd.read_csv(INPUT_FILE, dtype=str)

# Keep specific sickle-cell-related conditions for manual review.
sickle_keywords = [
    "Hb SS disease",
    "Sickle cell-hemoglobin C disease"
]

mask = df["Condition"].fillna("").str.contains(
    "|".join(sickle_keywords),
    case=False,
    regex=True
)

sickle_df = df[mask].copy()

# Add a review column rather than assuming every record is a training label.
sickle_df["DiseaseLabelReview"] = "Sickle-cell-related candidate"
sickle_df["TrainingReady"] = "No - requires further validation"

sickle_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== SICKLE-CELL CONDITION REVIEW ==========")
print(sickle_df.to_string(index=False))

print("\nTotal matching records:", len(sickle_df))
print("\nSaved:", OUTPUT_FILE)
