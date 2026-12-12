import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sequence_difference_report.csv"
)

df = pd.read_csv(INPUT)

def calculate_differences(ref, alt):
    differences = []

    for i in range(min(len(ref), len(alt))):
        if ref[i] != alt[i]:
            differences.append(
                f"{ref[i]}>{alt[i]} at position {i + 1}"
            )

    if len(ref) != len(alt):
        differences.append(
            f"Length change: {len(ref)} to {len(alt)}"
        )

    return "; ".join(differences) if differences else "No difference"

df["SequenceDifference"] = df.apply(
    lambda row: calculate_differences(
        row["ReferenceSequence"],
        row["AlternateSequence"]
    ),
    axis=1
)

df["GC_Reference"] = df["ReferenceSequence"].apply(
    lambda seq: round(
        (seq.count("G") + seq.count("C")) / len(seq) * 100, 2
    )
)

df["GC_Alternate"] = df["AlternateSequence"].apply(
    lambda seq: round(
        (seq.count("G") + seq.count("C")) / len(seq) * 100, 2
    )
)

df.to_csv(OUTPUT, index=False)

print("\n========== SEQUENCE DIFFERENCE REPORT ==========")

print("Total records:", len(df))

print("\nFirst 10 sequence differences:")

print(
    df[
        [
            "VariationID",
            "VariantType",
            "SequenceDifference",
            "GC_Reference",
            "GC_Alternate"
        ]
    ].head(10).to_string(index=False)
)

print("\nSaved:", OUTPUT)