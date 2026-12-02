from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
REFERENCE = PROJECT.parent / "reference"
RAW = PROJECT / "data" / "raw"
RESULTS = PROJECT / "results"
FIGURES = PROJECT / "figures"
