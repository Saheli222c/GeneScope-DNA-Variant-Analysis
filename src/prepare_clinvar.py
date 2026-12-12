
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "dataset" / "raw" / "variant_summary.txt.gz"
OUTPUT_FILE = BASE_DIR / "dataset" / "processed" / "selected_variants.csv"

# Target genes
TARGET_GENES = ["HBB", "HBA1", "HBA2", "CFTR"]

def main():

    print("Starting ClinVar dataset processing...")

    if not INPUT_FILE.exists():
        print("Dataset file not found!")
        return

    total_records = 0
    first_chunk = True

    for chunk in pd.read_csv(
        INPUT_FILE,
        sep="\t",
        compression="gzip",
        dtype=str,
        chunksize=100000,
        low_memory=False
    ):

        # Select records belonging to our target genes
        gene_mask = chunk["GeneSymbol"].fillna("").apply(
            lambda genes: any(
                gene in [g.strip() for g in genes.replace(";", "|").split("|")]
                for gene in TARGET_GENES
            )
        )

        selected = chunk[gene_mask].copy()

        if not selected.empty:

            selected.to_csv(
                OUTPUT_FILE,
                mode="w" if first_chunk else "a",
                index=False,
                header=first_chunk
            )

            first_chunk = False
            total_records += len(selected)

        print("Records collected:", total_records)

    print("\nProcessing completed!")
    print("Total records:", total_records)
    print("Output file:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
