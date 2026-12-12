
import pandas as pd
import gzip
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

REVIEW_FILE = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_evidence_report.csv"
)

CLINVAR_FILE = (
    BASE_DIR / "dataset" / "raw"
    / "variant_summary.txt.gz"
)

OUTPUT_FILE = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_coordinates.csv"
)

print("Loading reviewed HBB variants...")

review = pd.read_csv(REVIEW_FILE, dtype=str)

target_ids = set(review["VariationID"].dropna())

print("Unique VariationIDs:", len(target_ids))

columns = [
    "VariationID",
    "GeneSymbol",
    "Name",
    "Type",
    "Assembly",
    "ChromosomeAccession",
    "Chromosome",
    "PositionVCF",
    "ReferenceAlleleVCF",
    "AlternateAlleleVCF",
    "ClinicalSignificance",
    "ReviewStatus"
]

matches = []

print("\nSearching original ClinVar file...")

with gzip.open(CLINVAR_FILE, "rt", encoding="utf-8") as file:

    chunks = pd.read_csv(
        file,
        sep="\t",
        usecols=columns,
        dtype=str,
        chunksize=200000,
        low_memory=False
    )

    for chunk in chunks:

        selected = chunk[
            chunk["VariationID"].isin(target_ids)
            & chunk["Assembly"].eq("GRCh38")
            & chunk["ChromosomeAccession"].eq("NC_000011.10")
            & chunk["GeneSymbol"].str.split(";").apply(
                lambda genes: "HBB" in genes
            )
        ]

        if not selected.empty:
            matches.append(selected)

if matches:

    result = pd.concat(matches, ignore_index=True)

    result = result.drop_duplicates()

    result = result.merge(
        review,
        on="VariationID",
        how="left"
    )

    result.to_csv(OUTPUT_FILE, index=False)

    print("\n========== MATCHING RESULTS ==========")

    print("Matched rows:", len(result))
    print("Unique matched variants:", result["VariationID"].nunique())

    print("\nAssembly distribution:")
    print(result["Assembly"].value_counts())

    print("\nFirst 10 matching records:")

    print(
        result[
            [
                "VariationID",
                "Name",
                "PositionVCF",
                "ReferenceAlleleVCF",
                "AlternateAlleleVCF"
            ]
        ].head(10).to_string(index=False)
    )

    missing = target_ids - set(result["VariationID"])

    print("\nVariants without GRCh38 HBB match:", len(missing))

    if missing:
        print("Missing VariationIDs:", sorted(missing))

    print("\nSaved:", OUTPUT_FILE)

else:
    print("No matching GRCh38 HBB records found.")
