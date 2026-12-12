
import pandas as pd
import requests
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "dataset" / "processed" / "HBB_unique_variants.csv"
OUTPUT_DIR = BASE_DIR / "dataset" / "processed" / "RCV_records"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE, dtype=str, low_memory=False)

# Find the important sickle-cell variant
row = df[df["VariationID"] == "15333"]

if row.empty:
    raise ValueError("VariationID 15333 was not found.")

rcv_text = row.iloc[0]["RCVaccession"]

rcv_ids = sorted(set(
    item.strip()
    for item in rcv_text.split("|")
    if item.strip().startswith("RCV")
))

print("Total RCV records found:", len(rcv_ids))

all_records = []

for index, rcv in enumerate(rcv_ids, start=1):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

    params = {
        "db": "clinvar",
        "rettype": "clinvarset",
        "id": rcv
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        file_path = OUTPUT_DIR / f"{rcv}.xml"
        file_path.write_text(response.text, encoding="utf-8")

        all_records.append({
            "RCVaccession": rcv,
            "DownloadStatus": "Success",
            "XMLFile": str(file_path)
        })

        print(f"{index}/{len(rcv_ids)} downloaded: {rcv}")

    except requests.RequestException as error:
        all_records.append({
            "RCVaccession": rcv,
            "DownloadStatus": f"Failed: {error}",
            "XMLFile": ""
        })

        print(f"Failed: {rcv}")

    time.sleep(0.4)

summary = pd.DataFrame(all_records)
summary.to_csv(OUTPUT_DIR / "RCV_download_summary.csv", index=False)

print("\nRCV download process completed.")
print(summary["DownloadStatus"].value_counts())
