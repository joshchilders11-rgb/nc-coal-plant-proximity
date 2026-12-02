"""Do building footprints support the plant-block reading of method (c)?

Microsoft US Building Footprints (ODbL) are read from data/raw, which is not committed.
Footprints carry no use, so a large footprint is not proof of a plant building.
"""
import numpy as np
from rasterio.features import rasterize

BANDS = (0, 500, 2000, np.inf)   # m2; a reporting choice, not a building type


def largest_footprint(shape, transform, footprints):
    """Per cell, the area of the largest footprint touching it (0 where none does)."""
    geoms = sorted(footprints, key=lambda g: g.area)          # larger ones are burned last and win
    if not geoms:
        return np.zeros(shape)
    return rasterize([(g, g.area) for g in geoms], out_shape=shape, transform=transform,
                     fill=0, all_touched=True, dtype="float64")


def band_label(lo, hi):
    if lo == 0:
        return f"under {hi:,.0f} m2"
    return f"{lo:,.0f} m2 or more" if np.isinf(hi) else f"{lo:,.0f}-{hi:,.0f} m2"


def people_by_band(people, largest, keep, edges=BANDS):
    """Sum per-cell people over `keep`, by the band of the largest footprint touching each cell."""
    out = {"no footprint": float(people[keep & (largest == 0)].sum())}
    for lo, hi in zip(edges[:-1], edges[1:]):
        inside = keep & (largest > 0) & (largest >= lo) & (largest < hi)
        out[band_label(lo, hi)] = float(people[inside].sum())
    return out


FOOTPRINTS = "ms_buildings_near_plants.gpkg"
SOURCE = "https://minedbuildings.z5.web.core.windows.net/legacy/usbuildings-v2/NorthCarolina.geojson.zip"


def extract(zip_path):
    """Keep the footprints within about a kilometre of each plant's 1-mile circle (data/raw, not committed)."""
    import geopandas as gpd
    import pyogrio
    import areal
    import paths
    reach = areal.buffers((1,)).buffer(1000).to_crs("EPSG:4326")
    g = pyogrio.read_dataframe(f"/vsizip/{zip_path}", bbox=tuple(reach.total_bounds))
    g = g[g.intersects(reach.union_all())]
    g.to_file(paths.RAW / FOOTPRINTS, driver="GPKG")
    return len(g)


def footprints():
    import geopandas as gpd
    import paths
    path = paths.RAW / FOOTPRINTS
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing: download {SOURCE} and run buildings.extract(<zip>)")
    return gpd.read_file(path)


def plant_block_table():
    """Inside 1 mile: method (c) people by the footprints under them, in the plant's block and elsewhere."""
    import pandas as pd
    import areal
    import blocks
    import dasymetric
    import paths
    table = pd.read_csv(paths.RESULTS / "one_mile_blocks.csv", dtype={"GEOID20": str})
    table = table[table["holds_plant"]]          # Cliffside's plant is in an empty block
    p = blocks.block_pieces()
    p = p[p["distance"] == 1].assign(GEOID20=lambda d: d["GEOID20"].astype(str))
    fp = footprints()
    rows = []
    for code in table["Plant_Code"]:
        c = dasymetric.one_mile_cells(code)
        mine = fp.to_crs(c["crs"]).copy()
        largest = largest_footprint(c["land"].shape, c["transform"], list(mine.geometry))
        geoid = table.loc[table["Plant_Code"] == code, "GEOID20"].iloc[0]
        plant_block = c["block"] == 1 + int(c["blocks"].index[c["blocks"]["GEOID20"] == geoid][0])
        b = c["blocks"]
        centroids = mine.geometry.centroid
        ring_shape = areal.buffers((1,)).set_index("Plant_Code").to_crs(c["crs"]).geometry[code]
        in_ring = centroids.within(ring_shape)
        in_block = centroids.within(b.geometry[b["GEOID20"] == geoid].iloc[0]) & in_ring
        for where, keep, sel in (("plant block", c["ring"] & plant_block, in_block),
                                 ("rest of the 1-mile circle", c["ring"] & ~plant_block, in_ring & ~in_block)):
            here = p[p["Plant_Code"] == code]
            b_people = here.loc[(here["GEOID20"] == geoid) == (where == "plant block"), "Pop_Est"].sum()
            row = {"Plant_Code": code, "GEOID20": geoid, "where": where, "b_people": float(b_people),
                   "c_people": float(c["per_cell"][keep].sum()), "developed_cells": int(c["developed"][keep].sum())}
            row.update({f"c_people_{k}": v for k, v in people_by_band(c["per_cell"], largest, keep).items()})
            areas = mine.geometry[sel].area
            row.update({"footprints": int(sel.sum()), "footprints_under_500_m2": int((areas < 500).sum()),
                        "footprints_2000_m2_or_more": int((areas >= 2000).sum()),
                        "footprints_without_capture_date": int(mine.loc[sel, "capture_dates_range"].fillna("").eq("").sum()),
                        "capture_dates": "; ".join(sorted(set(mine.loc[sel, "capture_dates_range"].fillna("")) - {""}))})
            rows.append(row)
    return pd.DataFrame(rows)
