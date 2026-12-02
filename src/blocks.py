"""Method (b): 2020 Census block population, area-weighted to the rings."""
from functools import lru_cache

import geopandas as gpd
import pandas as pd

import areal
import census
import paths

RACE = {
    "P2_001N": "total", "P2_002N": "Hispanic or Latino",
    "P2_005N": "White", "P2_006N": "Black or African American",
    "P2_007N": "American Indian and Alaska Native", "P2_008N": "Asian",
    "P2_009N": "Native Hawaiian and Pacific Islander", "P2_010N": "Some other race",
    "P2_011N": "Two or more races",
}


@lru_cache
def all_blocks():
    """Blocks near the plants (TIGER/Line 2020, POP20 from the 2020 Census)."""
    reach = areal.buffers((5,))
    frames = []
    for s in areal.STATES:
        box = tuple(reach.to_crs("EPSG:4269").total_bounds)
        frames.append(gpd.read_file(paths.RAW / f"tl_2020_{s}_tabblock20.zip", bbox=box,
                                    columns=["GEOID20", "POP20"]))
    out = pd.concat(frames, ignore_index=True).to_crs(areal.CRS)
    out["block_m2"] = out.area
    return out[out.intersects(reach.union_all())].reset_index(drop=True)


def blocks_in(bounds_4269):
    """Blocks (id, 2020 population, geometry) that touch a bounding box in EPSG:4269."""
    frames = [gpd.read_file(paths.RAW / f"tl_2020_{s}_tabblock20.zip", bbox=tuple(bounds_4269),
                            columns=["GEOID20", "POP20"]) for s in areal.STATES]
    return pd.concat(frames, ignore_index=True)


def _pieces(zones):
    p = areal.intersect(zones, all_blocks(), ["GEOID20", "POP20", "block_m2"])
    p["share"] = p["piece_m2"] / p["block_m2"]
    p["Pop_Est"] = p["POP20"] * p["share"]
    return p


@lru_cache
def block_pieces():
    return _pieces(areal.rings())


@lru_cache
def cumulative_pieces():
    """Blocks inside the full 3- and 5-mile circles."""
    return _pieces(areal.buffers((3, 5)))


def area_weighted_blocks():
    return areal.summarise(block_pieces())


def race_by_block():
    counties = sorted(set(all_blocks()["GEOID20"].str[:5]))
    within = [(f"state:{c[:2]}", f"county:{c[2:]}") for c in counties]
    raw = census.fetch("2020/dec/pl", list(RACE), "block:*", within, "race_blocks_2020")
    raw["GEOID20"] = raw["state"] + raw["county"] + raw["tract"] + raw["block"]
    return raw.rename(columns=RACE)[["GEOID20", *RACE.values()]]
