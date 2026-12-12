
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

file = (
    BASE_DIR
    / "dataset"
    / "processed"
    / "RCV_records"
    / "RCV000016574.xml"
)

root = ET.parse(file).getroot()

def tag_name(element):
    return element.tag.split("}")[-1]

def print_tree(element, level=0):
    tag = tag_name(element)
    text = (element.text or "").strip()

    print("  " * level + tag + (": " + text if text else ""))

    for child in element:
        print_tree(child, level + 1)

for element in root.iter():
    if tag_name(element) == "GermlineClassification":
        print("========== GERMLINE CLASSIFICATION ==========")
        print_tree(element)
        break
