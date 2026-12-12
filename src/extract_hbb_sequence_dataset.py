
import pandas as pd
import gzip
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_variant_type_analysis.csv"
)

FASTA_FILE = (
    BASE_DIR / "dataset" / "reference_sequences"
    / "GRCh38_chromosome11.fna.gz"
)

OUTPUT_FILE = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

WINDOW = 50

print("Loading variant information...")

df = pd.read_csv(INPUT_FILE, dtype=str)

print("Loading chromosome 11...")

parts = []
found = False

with gzip.open(FASTA_FILE, "rt") as fasta:
    for line in fasta:
        line = line.strip()

        if line.startswith(">"):
            if found:
                break

            if "NC_000011.10" in line:
                found = True

        elif found:
            parts.append(line.upper())

if not found:
    raise ValueError("Chromosome 11 not found!")

chromosome = "".join(parts)

print("Chromosome length:", len(chromosome))

records = []

for _, row in df.iterrows():

    try:
        position = int(row["PositionVCF"])
        ref = row["ReferenceAlleleVCF"].upper()
        alt = row["AlternateAlleleVCF"].upper()

        if not ref or not alt or ref == "NA" or alt == "NA":
            raise ValueError("Missing allele")

        start = position - 1
        end = start + len(ref)

        if start < WINDOW or end > len(chromosome):
            raise ValueError("Position outside usable sequence range")

        observed = chromosome[start:end]

        if observed != ref:
            raise ValueError(
                f"Reference mismatch: expected {ref}, observed {observed}"
            )

        window_start = start - WINDOW
        window_end = end + WINDOW

        reference_window = chromosome[window_start:window_end]

        local_start = start - window_start
        local_end = local_start + len(ref)

        alternate_window = (
            reference_window[:local_start]
            + alt
            + reference_window[local_end:]
        )

        records.append({
            "VariationID": row["VariationID"],
            "VariantName": row["Name"],
            "VariantType": row["VariantType"],
            "PositionVCF": position,
            "ReferenceAllele": ref,
            "AlternateAllele": alt,
            "ReferenceSequence": reference_window,
            "AlternateSequence": alternate_window,
            "ReferenceLength": len(reference_window),
            "AlternateLength": len(alternate_window),
            "SequenceValidation": "PASS",
            "EvidenceCategory": row["EvidenceCategory"],
            "ReviewEvidence": row["ReviewEvidence"],
            "Conditions": row["Conditions"]
        })

    except Exception as error:
        print(
            "Skipped VariationID",
            row.get("VariationID"),
            ":",
            error
        )

result = pd.DataFrame(records)

result.to_csv(OUTPUT_FILE, index=False)

print("\n========== SEQUENCE EXTRACTION REPORT ==========")
print("Input variants:", len(df))
print("Successfully extracted:", len(result))
print("Failed or skipped:", len(df) - len(result))

print("\nSequence validation:")
if not result.empty:
    print(result["SequenceValidation"].value_counts())

print("\nVariant types:")
if not result.empty:
    print(result["VariantType"].value_counts())

print("\nSaved:", OUTPUT_FILE)
