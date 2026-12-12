
import pandas as pd
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed" / "HBB_sickle_candidates.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed" / "HBB_sickle_rcv_list.csv"
)

df = pd.read_csv(INPUT, dtype=str, low_memory=False)

records = []

for _, row in df.iterrows():

    accession_text = str(row.get("RCVaccession", ""))

    rcv_ids = re.findall(r"RCV\d+", accession_text)

    for rcv in set(rcv_ids):
        records.append({
            "RCVaccession": rcv,
            "VariationID": row["VariationID"],
            "VariantName": row["Name"]
        })

result = pd.DataFrame(records)

result = result.drop_duplicates(
    subset=["RCVaccession", "VariationID"]
)

result.to_csv(OUTPUT, index=False)

print("Sickle-related candidate variants:", len(df))
print("Unique RCV records:", result["RCVaccession"].nunique())
print("Total variant-RCV associations:", len(result))

print("\nFirst 20 RCV records:")
print(result.head(20).to_string(index=False))

print("\nSaved:", OUTPUT)
