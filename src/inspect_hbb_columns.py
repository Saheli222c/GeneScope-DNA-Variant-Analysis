
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_evidence_report.csv"
)

df = pd.read_csv(INPUT, dtype=str)

print("\n========== HBB REPORT COLUMNS ==========")
print(df.columns.tolist())

print("\n========== FIRST FIVE RECORDS ==========")
print(df.head().to_string(index=False))
