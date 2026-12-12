
import pandas as pd
import requests
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "processed" / "HBB_sickle_rcv_list.csv"

OUTPUT_DIR = (
    BASE_DIR / "dataset" / "processed" / "HBB_sickle_RCV_XML"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, dtype=str)

rcv_ids = sorted(df["RCVaccession"].dropna().unique())

print("Total unique RCV records:", len(rcv_ids))

session = requests.Session()
session.headers.update({
    "User-Agent": "DNA-Genetic-Disorder-Research/1.0"
})

results = []

for index, rcv in enumerate(rcv_ids, start=1):

    output_file = OUTPUT_DIR / f"{rcv}.xml"

    # Skip files already downloaded successfully.
    if output_file.exists() and output_file.stat().st_size > 0:
        results.append({
            "RCVaccession": rcv,
            "Status": "Already downloaded"
        })
        continue

    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

    params = {
        "db": "clinvar",
        "rettype": "clinvarset",
        "id": rcv
    }

    try:
        response = session.get(url, params=params, timeout=40)
        response.raise_for_status()

        if "ClinVarResult-Set" not in response.text:
            raise ValueError("Unexpected XML response")

        output_file.write_text(
            response.text,
            encoding="utf-8"
        )

        status = "Success"

    except Exception as error:
        status = f"Failed: {error}"

    results.append({
        "RCVaccession": rcv,
        "Status": status
    })

    if index % 25 == 0 or index == len(rcv_ids):
        print(f"Processed {index}/{len(rcv_ids)}")

    time.sleep(0.4)

summary = pd.DataFrame(results)

summary.to_csv(
    OUTPUT_DIR / "download_summary.csv",
    index=False
)

print("\n========== DOWNLOAD SUMMARY ==========")
print(summary["Status"].value_counts().to_string())
print("\nSummary saved successfully.")
