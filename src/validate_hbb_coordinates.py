
import pandas as pd
import gzip
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_coordinates.csv"
)

FASTA_FILE = (
    BASE_DIR / "dataset" / "reference_sequences"
    / "GRCh38_chromosome11.fna.gz"
)

OUTPUT_FILE = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_coordinate_validation.csv"
)

df = pd.read_csv(CSV_FILE, dtype=str)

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

print("Chromosome loaded:", len(chromosome))

results = []

for _, row in df.iterrows():

    try:
        position = int(row["PositionVCF"])
        ref = row["ReferenceAlleleVCF"].upper()
        alt = row["AlternateAlleleVCF"].upper()

        start = position - 1
        observed = chromosome[start:start + len(ref)]

        valid = observed == ref

        results.append({
            "VariationID": row["VariationID"],
            "Position": position,
            "ExpectedReference": ref,
            "ObservedReference": observed,
            "AlternateAllele": alt,
            "Validation": "PASS" if valid else "FAIL"
        })

    except Exception as error:
        results.append({
            "VariationID": row["VariationID"],
            "Validation": f"ERROR: {error}"
        })

result_df = pd.DataFrame(results)

result_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== VALIDATION RESULTS ==========")

print(result_df["Validation"].value_counts())

print("\nFirst 15 records:")
print(result_df.head(15).to_string(index=False))

print("\nSaved:", OUTPUT_FILE)
