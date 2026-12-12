
import pandas as pd
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "dataset" / "processed" / "RCV_records"
OUTPUT_FILE = BASE_DIR / "dataset" / "processed" / "HBB_RCV_extracted.csv"

def tag_name(element):
    return element.tag.split("}")[-1]

def get_text(element, target):
    for child in element.iter():
        if tag_name(child) == target and child.text:
            return child.text.strip()
    return ""

records = []

for file in sorted(INPUT_DIR.glob("RCV*.xml")):
    root = ET.parse(file).getroot()

    title = get_text(root, "Title")
    condition = title.split(" AND ", 1)[1] if " AND " in title else ""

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

result = pd.DataFrame(records)
result.to_csv(OUTPUT_FILE, index=False)

print("\n========== FINAL RCV CLASSIFICATION ==========")
print(result.to_string(index=False))

print("\nClassification counts:")
print(result["ClinicalSignificance"].value_counts(dropna=False))

print("\nSaved:", OUTPUT_FILE)
