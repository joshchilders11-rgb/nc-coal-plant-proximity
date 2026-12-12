from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
REFERENCE = PROJECT / "reference"
STYLE = PROJECT / "style"
RAW = PROJECT / "data" / "raw"
RESULTS = PROJECT / "results"
FIGURES = PROJECT / "figures"

# Large downloads that are not in the repository (see "How to reproduce" in the README).
# A * stands for the date stamp the Census site adds to the download folder.
RAW_INPUTS = (
    *[f"reference/tl_2024_{s}_bg/tl_2024_{s}_bg.shp" for s in ("37", "45", "51")],
    "reference/ACSDT5Y2024.B01003*/*-Data.csv",
    *[f"data/raw/tl_2020_{s}_tabblock20.zip" for s in ("37", "45", "51")],
    *[f"data/raw/nlcd2025_{p}.tif" for p in (2712, 2721, 2727, 6250, 8042)],
)


def raw_inputs_missing(project=None):
    """Names from RAW_INPUTS with no file under the project folder."""
    project = PROJECT if project is None else Path(project)
    return [rel for rel in RAW_INPUTS if not any(project.glob(rel))]
