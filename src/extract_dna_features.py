import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_sickle_sequence_dataset.csv"
)

OUTPUT = (
    BASE_DIR / "dataset" / "processed"
    / "HBB_DNA_features.csv"
)

df = pd.read_csv(INPUT)

def extract_features(sequence):
    sequence = sequence.upper()

    length = len(sequence)

    counts = {
        "A": sequence.count("A"),
        "T": sequence.count("T"),
        "G": sequence.count("G"),
        "C": sequence.count("C")
    }

    features = {
        "SequenceLength": length,
        "A_Count": counts["A"],
        "T_Count": counts["T"],
        "G_Count": counts["G"],
        "C_Count": counts["C"],
        "A_Percentage": counts["A"] / length * 100,
        "T_Percentage": counts["T"] / length * 100,
        "G_Percentage": counts["G"] / length * 100,
        "C_Percentage": counts["C"] / length * 100,
        "GC_Content": (
            (counts["G"] + counts["C"]) / length * 100
        )
    }

    return features


reference_features = df["ReferenceSequence"].apply(
    extract_features
).apply(pd.Series).add_prefix("Reference_")

alternate_features = df["AlternateSequence"].apply(
    extract_features
).apply(pd.Series).add_prefix("Alternate_")

result = pd.concat(
    [
        df[[
            "VariationID",
            "VariantType",
            "EvidenceCategory"
        ]],
        reference_features,
        alternate_features
    ],
    axis=1
)

result.to_csv(OUTPUT, index=False)

print("\n========== DNA FEATURE EXTRACTION REPORT ==========")

print("Total records:", len(result))
print("Total features:", len(result.columns))

print("\nFirst 5 records:")

print(result.head().to_string(index=False))

print("\nMissing values:")
print(result.isnull().sum().sum())

print("\nSaved:", OUTPUT)