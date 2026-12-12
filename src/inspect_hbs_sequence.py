
import pandas as pd
import gzip
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "dataset" / "raw" / "variant_summary.txt.gz"

columns = [
    "VariationID",
    "GeneSymbol",
    "Name",
    "Assembly",
    "ChromosomeAccession",
    "Chromosome",
    "PositionVCF",
    "ReferenceAlleleVCF",
    "AlternateAlleleVCF",
    "ClinicalSignificance",
    "ReviewStatus"
]

print("Searching for the canonical HbS variant...")

with gzip.open(INPUT, "rt", encoding="utf-8") as file:

    chunks = pd.read_csv(
        file,
        sep="\t",
        usecols=columns,
        chunksize=200000,
        low_memory=False
    )

    results = []

    for chunk in chunks:

        match = chunk[
            (chunk["VariationID"].astype(str) == "15333") &
            (chunk["Assembly"] == "GRCh38")
        ]

        if not match.empty:
            results.append(match)

if results:

    df = pd.concat(results, ignore_index=True)

    print("\n========== HbS VARIANT DETAILS ==========")

    print(df.to_string(index=False))

    output = (
        BASE_DIR / "dataset" / "processed"
        / "HbS_sequence_details.csv"
    )

    df.to_csv(output, index=False)

    print("\nSaved:", output)

else:
    print("No GRCh38 record found for VariationID 15333.")
