
import pandas as pd
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

XML_DIR = BASE_DIR / "dataset" / "processed" / "HBB_sickle_RCV_XML"

RCV_LIST = BASE_DIR / "dataset" / "processed" / "HBB_sickle_rcv_list.csv"

OUTPUT = BASE_DIR / "dataset" / "processed" / "HBB_sickle_RCV_validated.csv"

mapping = pd.read_csv(RCV_LIST, dtype=str)

def tag_name(element):
    return element.tag.split("}")[-1]

def get_text(element, target):
    for child in element.iter():
        if tag_name(child) == target and child.text:
            return child.text.strip()
    return ""

records = []

for file in sorted(XML_DIR.glob("RCV*.xml")):
    try:
        root = ET.parse(file).getroot()

        title = get_text(root, "Title")
        condition = (
            title.split(" AND ", 1)[1]
            if " AND " in title else ""
        )

        classification = ""
        review_status = ""

        for element in root.iter():
            if tag_name(element) == "GermlineClassification":
                classification = get_text(element, "Description")
                review_status = get_text(element, "ReviewStatus")
                break

        records.append({
            "RCVaccession": file.stem,
            "Condition": condition,
            "ClinicalSignificance": classification,
            "ReviewStatus": review_status
        })

    except Exception as error:
        records.append({
            "RCVaccession": file.stem,
            "Condition": "",
            "ClinicalSignificance": "",
            "ReviewStatus": f"XML Error: {error}"
        })

result = pd.DataFrame(records)

# Add the corresponding variant information.
result = result.merge(
    mapping,
    on="RCVaccession",
    how="left"
)

result.to_csv(OUTPUT, index=False)

print("\n========== EXTRACTION SUMMARY ==========")
print("Total XML files:", len(records))
print("Total extracted records:", len(result))

print("\nClinical significance:")
print(result["ClinicalSignificance"].value_counts(dropna=False))

print("\nFirst 15 records:")
print(result.head(15).to_string(index=False))

print("\nSaved:", OUTPUT)
