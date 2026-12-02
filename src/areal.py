"""Rings around the plants and area-weighted population, matching the ArcGIS model."""
from functools import lru_cache

import geopandas as gpd
import pandas as pd

import paths

CRS = "EPSG:32119"           # NAD 1983 StatePlane North Carolina, metres
METRES_PER_MILE = 1609.344
M2_PER_SQMI = METRES_PER_MILE ** 2
DISTANCES = (1, 3, 5)
STATES = ("37", "51", "45")  # NC, VA, SC
WEST_TO_EAST = (2721, 2727, 8042, 2712, 6250)  # Cliffside, Marshall, Belews Creek, Roxboro, Mayo


@lru_cache
def plants():
    df = pd.read_csv(paths.REFERENCE / "p2_plants.csv", encoding="utf-8-sig")
    points = gpd.points_from_xy(df["Longitude"], df["Latitude"], crs="EPSG:4326")
    return gpd.GeoDataFrame(df, geometry=points).to_crs(CRS)


def buffers(distances=DISTANCES):
    """Full circles (cumulative areas), one row per plant and distance."""
    rows = []
    for p in plants().itertuples():
        for d in distances:
            circle = p.geometry.buffer(d * METRES_PER_MILE, quad_segs=90)
            rows.append({"Plant_Code": p.Plant_Code, "Plant_Name": p.Plant_Name,
                         "distance": d, "geometry": circle})
    return gpd.GeoDataFrame(rows, crs=CRS)


def rings():
    """Non-overlapping rings: 0-1, 1-3 and 3-5 miles."""
    out = buffers()
    inner = {(r.Plant_Code, r.distance): r.geometry for r in out.itertuples()}
    previous = {3: 1, 5: 3}
    out["geometry"] = [
        r.geometry.difference(inner[(r.Plant_Code, previous[r.distance])])
        if r.distance in previous else r.geometry
        for r in out.itertuples()
    ]
    out["Band"] = out["distance"].map({1: "0-1 mi", 3: "1-3 mi", 5: "3-5 mi"})
    out["ring_sqmi"] = out.area / M2_PER_SQMI
    return out


@lru_cache
def block_groups():
    """All 2024 block groups in NC, VA and SC with ACS 2020-2024 population."""
    frames = [gpd.read_file(paths.REFERENCE / f"tl_2024_{s}_bg" / f"tl_2024_{s}_bg.shp") for s in STATES]
    bg = pd.concat(frames, ignore_index=True).to_crs(CRS)
    acs_file = next(paths.REFERENCE.glob("ACSDT5Y2024.B01003*/*-Data.csv"))
    acs = pd.read_csv(acs_file, encoding="utf-8-sig").rename(
        columns={"B01003_001E": "Population", "B01003_001M": "Population_MOE"})
    bg = bg.merge(acs, left_on="GEOIDFQ", right_on="GEO_ID", how="left", validate="one_to_one")
    if bg["Population"].isna().any():
        raise ValueError(f"{bg['Population'].isna().sum()} block groups have no ACS row")
    bg["BG_Area_m2"] = bg.area   # before any intersect
    return bg


def intersect(zones, source, keep):
    """Pieces of `source` inside `zones`, with each piece's area in square metres."""
    pieces = gpd.overlay(source[[*keep, "geometry"]],
                         zones[["Plant_Code", "distance", "geometry"]],
                         how="intersection", keep_geom_type=True)
    pieces["piece_m2"] = pieces.area
    return pieces


@lru_cache
def block_group_pieces():
    pieces = intersect(rings(), block_groups(), ["GEOIDFQ", "Population", "BG_Area_m2"])
    pieces["Pop_Est"] = pieces["Population"] * pieces["piece_m2"] / pieces["BG_Area_m2"]
    return pieces


def summarise(pieces, value="Pop_Est"):
    """Sum a piece-level estimate to the 15 rings and divide by total ring area."""
    r = rings()[["Plant_Code", "Plant_Name", "distance", "Band", "ring_sqmi"]]
    totals = pieces.groupby(["Plant_Code", "distance"])[value].sum().rename("SUM_Pop_Est").reset_index()
    out = r.merge(totals, how="left").fillna({"SUM_Pop_Est": 0})
    out["Density_sqmi"] = out["SUM_Pop_Est"] / out["ring_sqmi"]
    return out


def area_weighted_block_groups():
    return summarise(block_group_pieces())
