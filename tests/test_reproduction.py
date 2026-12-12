"""The Python result must match the ArcGIS result (reference/p2_bands.csv) within 1%."""
import pandas as pd
import pytest

import areal
import paths

TOLERANCE = 0.01
EXPECTED = pd.read_csv(paths.REFERENCE / "p2_bands.csv", encoding="utf-8-sig")
CASES = [
    (int(r.Plant_Code), int(r.distance), field, getattr(r, field))
    for r in EXPECTED.itertuples()
    for field in ("SUM_Pop_Est", "Density_sqmi")
]


@pytest.fixture(scope="module")
def result():
    return areal.area_weighted_block_groups().set_index(["Plant_Code", "distance"])


def test_there_are_15_reference_bands():
    assert len(EXPECTED) == 15 and len(CASES) == 30


@pytest.mark.needs_raw
@pytest.mark.parametrize("plant,distance,field,expected", CASES)
def test_matches_arcgis(result, plant, distance, field, expected):
    got = result.loc[(plant, distance), field]
    assert abs(got / expected - 1) <= TOLERANCE, f"{got} vs {expected}"


@pytest.mark.needs_raw
def test_pieces_match_arcgis(result):
    """Same block group pieces as the ArcGIS intersect, apart from slivers."""
    ref = pd.read_csv(paths.REFERENCE / "p2_pieces.csv", encoding="utf-8-sig")
    key = ["Plant_Code", "distance", "GEOIDFQ"]
    ours = areal.block_group_pieces().set_index(key)["Pop_Est"]
    theirs = ref.assign(distance=ref["distance"].astype(int)).groupby(key)["Pop_Est"].sum()
    gap = ours.sub(theirs, fill_value=0).abs()
    assert gap.max() < 10, gap.sort_values().tail()
