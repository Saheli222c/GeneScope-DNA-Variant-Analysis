
import pandas as pd
import gzip
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "raw" / "variant_summary.txt.gz"

with gzip.open(INPUT, "rt", encoding="utf-8") as file:
    df = pd.read_csv(file, sep="\t", nrows=5, low_memory=False)

print("\n========== AVAILABLE SEQUENCE COLUMNS ==========")

for column in df.columns:
    if any(word in column.lower() for word in [
        "sequence", "reference", "alternate",
        "allele", "variation", "position", "chromosome"
    ]):
        print(column)

print("\n========== SAMPLE DATA ==========")

print(df.head(2).to_string(index=False))
