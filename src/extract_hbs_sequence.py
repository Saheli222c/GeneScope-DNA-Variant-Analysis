
import gzip
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FASTA_FILE = (
    BASE_DIR / "dataset" / "reference_sequences"
    / "GRCh38_chromosome11.fna.gz"
)

OUTPUT_FILE = (
    BASE_DIR / "dataset" / "processed"
    / "HbS_DNA_sequence.txt"
)

TARGET_HEADER = "NC_000011.10"

# ClinVar GRCh38 VCF coordinates
POSITION = 5227002
EXPECTED_REF = "T"
ALT = "A"
WINDOW = 50

print("Searching for chromosome 11...")

sequence_parts = []
found = False

with gzip.open(FASTA_FILE, "rt") as fasta:

    for line in fasta:

        line = line.strip()

        if line.startswith(">"):

            if found:
                break

            if TARGET_HEADER in line:
                found = True
                print("Found:", line)

        elif found:
            sequence_parts.append(line.upper())

if not found:
    raise ValueError("Chromosome NC_000011.10 not found!")

chromosome = "".join(sequence_parts)

print("Chromosome sequence length:", len(chromosome))

# VCF position is 1-based; Python index is 0-based
index = POSITION - 1

actual_ref = chromosome[index]

print("Reference base at position:", actual_ref)

if actual_ref != EXPECTED_REF:
    raise ValueError(
        f"Reference mismatch! Expected {EXPECTED_REF}, "
        f"but found {actual_ref}. Do not continue."
    )

start = max(0, index - WINDOW)
end = min(len(chromosome), index + WINDOW + 1)

reference_window = chromosome[start:end]

# Apply the single-base substitution
variant_index = index - start

alternate_window = (
    reference_window[:variant_index]
    + ALT
    + reference_window[variant_index + 1:]
)

with open(OUTPUT_FILE, "w") as file:

    file.write("HbS Variant DNA Sequence Report\n")
    file.write(f"Chromosome: {TARGET_HEADER}\n")
    file.write(f"Position: {POSITION}\n")
    file.write(f"Reference allele: {EXPECTED_REF}\n")
    file.write(f"Alternate allele: {ALT}\n")
    file.write(f"Reference window: {reference_window}\n")
    file.write(f"Alternate window: {alternate_window}\n")

print("\n========== HbS DNA SEQUENCE ==========")
print("Reference:", reference_window)
print("Alternate:", alternate_window)
print("\nSequence saved:", OUTPUT_FILE)
