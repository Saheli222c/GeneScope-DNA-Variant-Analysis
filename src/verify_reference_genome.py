
import gzip
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FASTA_FILE = (
    BASE_DIR / "dataset" / "reference_sequences"
    / "GRCh38_chromosome11.fna.gz"
)

print("Checking reference genome...")

if not FASTA_FILE.exists():
    print("ERROR: FASTA file not found!")
else:
    with gzip.open(FASTA_FILE, "rt") as file:
        for i in range(10):
            line = file.readline()
            if not line:
                break
            print(line.rstrip())

    print("\nReference genome file is readable!")
