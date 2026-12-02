"""Method (c): ACS block group population placed only on developed land (NLCD 21-24)."""
import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.features import rasterize

import areal
import paths

WCS = "https://dmsdata.cr.usgs.gov/geoserver/mrlc_Land-Cover-Native_conus_year_data/wcs"
COVERAGE = "mrlc_Land-Cover-Native_conus_year_data:Land-Cover-Native_conus_year_data"
YEAR = "2025-01-01T00:00:00.000Z"
ORIGIN_X, ORIGIN_Y, CELL = -2415585.0, 3314805.0, 30.0   # native NLCD grid
NLCD_LABEL = "Annual NLCD land cover, year 2025 (Collection 1.2), MRLC web coverage service"
NLCD_CLASSES = {11, 12, 21, 22, 23, 24, 31, 41, 42, 43, 52, 71, 81, 82, 90, 95}
DEVELOPED = (21, 22, 23, 24)   # each developed cell has weight 1; every other class has weight 0


def allocate(land, zone, ring, population):
    """Spread each zone's people evenly over its developed cells; sum by (zone, ring).

    `zone` and `ring` hold positive ids, 0 = none. Every zone in `population` must be
    complete in the arrays, otherwise its developed-cell count would be too small.
    """
    developed = np.isin(land, DEVELOPED)
    out = {}
    for z, people in population.items():
        mine = developed & (zone == z)
        total = int(mine.sum())
        if total == 0:
            if people == 0:
                continue
            raise ValueError(f"zone {z} has {people} people and no developed cells")
        ids, n = np.unique(ring[mine], return_counts=True)
        for r, k in zip(ids, n):
            if r > 0:
                out[(int(z), int(r))] = people * int(k) / total
    return out


def plant_window(plant_code):
    """Cached NLCD window covering every block group that touches the plant's rings."""
    paths.RAW.mkdir(parents=True, exist_ok=True)
    path = paths.RAW / f"nlcd2025_{plant_code}.tif"
    pieces = areal.block_group_pieces()
    ids = pieces.loc[pieces["Plant_Code"] == plant_code, "GEOIDFQ"].unique()
    bg = areal.block_groups()
    bg = bg[bg["GEOIDFQ"].isin(ids)]
    if not path.exists():
        x0, y0, x1, y1 = bg.to_crs("EPSG:5070").total_bounds
        # Snap outward to the native grid so cells are copied, never resampled.
        x0 = ORIGIN_X + CELL * (np.floor((x0 - ORIGIN_X) / CELL) - 2)
        x1 = ORIGIN_X + CELL * (np.ceil((x1 - ORIGIN_X) / CELL) + 2)
        y1 = ORIGIN_Y - CELL * (np.floor((ORIGIN_Y - y1) / CELL) - 2)
        y0 = ORIGIN_Y - CELL * (np.ceil((ORIGIN_Y - y0) / CELL) + 2)
        params = {"service": "WCS", "version": "1.0.0", "request": "GetCoverage",
                  "coverage": COVERAGE, "crs": "EPSG:5070", "bbox": f"{x0},{y0},{x1},{y1}",
                  "resx": 30, "resy": 30, "format": "GeoTIFF", "time": YEAR}
        r = requests.get(WCS, params=params, timeout=300)
        r.raise_for_status()
        if r.content[:2] not in (b"II", b"MM"):
            raise RuntimeError(r.text[:500])
        path.write_bytes(r.content)
    with rasterio.open(path) as src:
        offset = (src.transform.c - ORIGIN_X) / CELL, (ORIGIN_Y - src.transform.f) / CELL
        if abs(src.res[0] - CELL) > 1e-4 or max(abs(o - round(o)) for o in offset) > 0.01:
            raise ValueError(f"{path.name} is not on the native NLCD grid")
        data = src.read(1)
        unknown = set(np.unique(data)) - NLCD_CLASSES
        if unknown:
            raise ValueError(f"{path.name} holds values that are not NLCD classes: {unknown}")
        return data, src.transform, src.crs, bg


def dasymetric_pieces():
    rows, rings = [], areal.rings()
    for code in areal.WEST_TO_EAST:
        land, transform, crs, bg = plant_window(code)
        bg = bg.to_crs(crs).reset_index(drop=True)
        mine = rings[rings["Plant_Code"] == code].to_crs(crs)
        def burn(shapes):
            return rasterize(shapes, out_shape=land.shape, transform=transform, fill=0, dtype="int32")
        zone = burn([(g, i + 1) for i, g in enumerate(bg.geometry)])
        ring = burn(list(zip(mine.geometry, mine["distance"])))
        pops = {i + 1: p for i, p in enumerate(bg["Population"])}
        for (z, d), people in allocate(land, zone, ring, pops).items():
            rows.append({"Plant_Code": code, "distance": d,
                         "GEOIDFQ": bg["GEOIDFQ"][z - 1], "Pop_Est": people})
    return pd.DataFrame(rows)


def land_shares():
    """Developed and open-water share of each ring, for the README."""
    rows, rings = [], areal.rings()
    for code in areal.WEST_TO_EAST:
        land, transform, crs, _ = plant_window(code)
        mine = rings[rings["Plant_Code"] == code].to_crs(crs)
        for r in mine.itertuples():
            inside = rasterize([(r.geometry, 1)], out_shape=land.shape, transform=transform, fill=0).astype(bool)
            rows.append({"Plant_Code": code, "distance": r.distance,
                         "developed_pct": 100 * np.isin(land[inside], DEVELOPED).mean(),
                         "water_pct": 100 * (land[inside] == 11).mean()})
    return pd.DataFrame(rows)


def dasymetric():
    return areal.summarise(dasymetric_pieces())


def empty_block_share():
    """Share of each ring's developed cells lying in 2020 blocks with zero residents.

    Such cells (plant sites, substations, roads) still receive people under method (c).
    """
    import blocks
    rows, rings, b = [], areal.rings(), blocks.all_blocks()
    for code in areal.WEST_TO_EAST:
        land, transform, crs, _ = plant_window(code)
        shape = dict(out_shape=land.shape, transform=transform, fill=0)
        near = b[b.intersects(rings[rings["Plant_Code"] == code].union_all())].to_crs(crs)
        empty = rasterize([(g, 1) for g in near.loc[near["POP20"] == 0].geometry], **shape).astype(bool)
        for r in rings[rings["Plant_Code"] == code].to_crs(crs).itertuples():
            mine = rasterize([(r.geometry, 1)], **shape).astype(bool) & np.isin(land, DEVELOPED)
            rows.append({"Plant_Code": code, "distance": r.distance,
                         "developed_in_empty_blocks_pct": 100 * empty[mine].mean()})
    return pd.DataFrame(rows)
