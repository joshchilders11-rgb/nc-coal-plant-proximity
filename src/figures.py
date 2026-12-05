import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import box

import sys

import areal
import dasymetric
import paths

# Fonts, sizes and colors come from style/ at the repository root. To change them, edit
# style/portfolio.mplstyle (fonts, sizes) or style/palette.py (colors), then rerun run.py.
sys.path.insert(0, str(paths.PROJECT.parent / "style"))
import palette  # noqa: E402

palette.use()
INK, MUTED, GRID = palette.INK, palette.MUTED, palette.GRID
METHODS = [("a_block_groups", "(a) ACS block groups, area-weighted", palette.METHOD["a_block_groups"], "o"),
           ("b_blocks", "(b) 2020 Census blocks, area-weighted", palette.METHOD["b_blocks"], "s"),
           ("c_dasymetric", "(c) ACS block groups on developed land", palette.METHOD["c_dasymetric"], "D")]
BREAKS = [0, 50, 150, 300, 1000, 100000]          # people per sq mi, first three from the ArcGIS layout
RAMP = palette.DENSITY_RAMP
LC = palette.LANDCOVER
LABELS = ["under 50", "50-149", "150-299", "300-999", "1,000 or more"]


def _save(fig, name):
    fig.savefig(paths.FIGURES / name, dpi=200, bbox_inches="tight")
    plt.close(fig)


def method_chart(c):
    fig, ax = plt.subplots(figsize=(8, 7))
    y, ticks, labels = 0, [], []
    for code in areal.WEST_TO_EAST:
        g = c[c["Plant_Code"] == code]
        ax.text(11, y - 0.8, g["Plant_Name"].iloc[0], weight="bold", va="center", ha="left")
        for r in g.itertuples():
            vals = [getattr(r, m[0]) for m in METHODS]
            ax.plot([min(vals), max(vals)], [y, y], color=palette.BAND, lw=2, zorder=1)
            for (col, _, color, mark), v, dy in zip(METHODS, vals, (0, -0.2, 0.2)):
                ax.scatter(v, y + dy, color=color, marker=mark, s=44, zorder=3, edgecolor="white", linewidth=0.8)
            ticks.append(y); labels.append(r.Band); y += 1
        y += 1.2
    ax.set_xscale("log"); ax.set_xlim(10, 50000)
    ax.set_xticks([10, 100, 1000, 10000]); ax.set_xticklabels(["10", "100", "1,000", "10,000"])
    ax.set_yticks(ticks, labels); ax.set_ylim(y - 1, -1.6)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Estimated residents (log scale)")
    ax.set_title("The method matters most inside 1 mile and little at 3-5 miles")
    ax.legend(handles=[Line2D([], [], color=c_, marker=m, ls="", ms=7, label=l) for _, l, c_, m in METHODS],
              loc="upper center", bbox_to_anchor=(0.45, -0.08), ncol=1)
    _save(fig, "method_comparison.png")


def _scale(ax, miles, x=0.06, y=0.05):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    sx, sy, length = x0 + x * (x1 - x0), y0 + y * (y1 - y0), miles * areal.METRES_PER_MILE
    ax.plot([sx, sx + length], [sy, sy], color=INK, lw=2.5, solid_capstyle="butt", zorder=9)
    ax.text(sx + length / 2, sy + 0.015 * (y1 - y0), f"{miles} mi", ha="center", va="bottom", zorder=9,
            bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1))


def _frame(ax):
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel("")
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_color(palette.RULE)


def plant_map(code, c):
    plant = areal.plants().set_index("Plant_Code").loc[code]
    rings = areal.rings()[areal.rings()["Plant_Code"] == code]
    bg = areal.block_groups()
    reach = plant.geometry.buffer(5.6 * areal.METRES_PER_MILE)
    near = bg[bg.intersects(box(*reach.bounds))].copy()
    near["density"] = near["Population"] / (near["BG_Area_m2"] / areal.M2_PER_SQMI)
    states = near.dissolve("STATEFP")
    border = None                              # only the line the two states share
    if len(states) > 1:
        border = gpd.GeoSeries([states.geometry.iloc[0].buffer(5).intersection(
            states.geometry.iloc[1].boundary)], crs=areal.CRS)
    x0, y0, x1, y1 = reach.bounds
    fig, axes = plt.subplots(1, 2, figsize=(11, 6.1))
    fig.subplots_adjust(wspace=0.06, left=0.03, right=0.97, top=0.88, bottom=0.14)
    near.plot(ax=axes[0], column="density", cmap=ListedColormap(RAMP), norm=BoundaryNorm(BREAKS, 5),
              edgecolor="white", linewidth=0.5)
    axes[0].legend(handles=[Patch(color=k, label=l) for k, l in zip(RAMP, LABELS)], title="Residents per sq mi (ACS 2020-24)",
                   loc="upper left", bbox_to_anchor=(0, -0.01), ncol=3, fontsize=8, title_fontsize=8, alignment="left")
    axes[0].set_title("Block group density", fontsize=10, weight="normal")
    land, transform, crs, _ = dasymetric.plant_window(code)
    import rasterio.warp
    shape = (int((y1 - y0) / 30), int((x1 - x0) / 30))
    t = rasterio.transform.from_bounds(x0, y0, x1, y1, shape[1], shape[0])
    show = np.zeros(shape, "uint8")
    rasterio.warp.reproject(land, show, src_transform=transform, src_crs=crs, dst_transform=t,
                            dst_crs=areal.CRS, resampling=rasterio.warp.Resampling.nearest)
    nobody = np.zeros(shape, "uint8")
    rasterio.warp.reproject(dasymetric.empty_block_mask(code).astype("uint8"), nobody, src_transform=transform, src_crs=crs,
                            dst_transform=t, dst_crs=areal.CRS, resampling=rasterio.warp.Resampling.nearest)
    built = np.isin(show, dasymetric.DEVELOPED)
    cls = np.select([built & (nobody == 0), built, show == 11, show == 0], [1, 4, 2, 3], 0)
    axes[1].imshow(cls, extent=(x0, x1, y0, y1), cmap=ListedColormap([LC["other"], LC["developed"], LC["water"], LC["outside"], LC["developed_empty"]]), vmin=0, vmax=4,
                   interpolation="nearest")
    axes[1].legend(handles=[Patch(color=LC["developed"], label="Developed (21-24): weight 1"),
                            Patch(color=LC["developed_empty"], label="Developed, 2020 block with no residents: weight 0"),
                            Patch(color=LC["water"], label="Open water: weight 0"),
                            Patch(facecolor=LC["other"], edgecolor=palette.RULE, label="Other land: weight 0")],
                   title="NLCD 2025 land cover", loc="upper left", bbox_to_anchor=(0, -0.01), ncol=2,
                   fontsize=8, title_fontsize=8, alignment="left")
    axes[1].set_title("Where method (c) puts people", fontsize=10, weight="normal")
    for ax in axes:
        rings.boundary.plot(ax=ax, color=INK, lw=1.1)
        if border is not None:
            border.plot(ax=ax, color=INK, lw=1.4, linestyle=(0, (5, 3)))
        ax.scatter(*plant.geometry.coords[0], color=INK, marker="^", s=55, zorder=8, edgecolor="white")
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); _frame(ax)
        for d in (1, 3, 5):
            ax.text(plant.geometry.x, plant.geometry.y + d * areal.METRES_PER_MILE, f"{d} mi", fontsize=7, ha="center",
                    va="center", bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.85))
        _scale(ax, 2)
    tot = c[c["Plant_Code"] == code][["a_block_groups", "b_blocks", "c_dasymetric"]].sum()
    fig.suptitle(f"{plant.Plant_Name}, {plant.County} County: {tot.iloc[0]:,.0f} (a), {tot.iloc[1]:,.0f} (b) or "
                 f"{tot.iloc[2]:,.0f} (c) residents within 5 miles", x=0.03, ha="left", weight="bold", y=0.965)
    note = "Dashed line: state border. " if len(states) > 1 else ""
    fig.text(0.03, 0.0, "(a) ACS block groups, area-weighted; (b) 2020 Census blocks, area-weighted; (c) ACS block groups "
             "on developed land. " + note + "\nSources: U.S. Census Bureau ACS 2020-2024, 2020 Census, TIGER/Line; "
             "USGS Annual NLCD 2025 (Collection 1.2). NAD83 / North Carolina (EPSG:32119), north up. Author: Josh Childers.",
             fontsize=7, color=MUTED)
    _save(fig, f"map_{areal.WEST_TO_EAST.index(code) + 1}_{plant.Plant_Name.split()[0].lower()}.png")


def locator():
    bg = areal.block_groups()
    counties = bg.dissolve(["STATEFP", "COUNTYFP"]).reset_index()
    nc = counties[counties["STATEFP"] == "37"]
    fig, ax = plt.subplots(figsize=(11, 5))
    counties[counties["STATEFP"] != "37"].plot(ax=ax, color=palette.LAND_FAINT, edgecolor=GRID, lw=0.4)
    nc.plot(ax=ax, color=palette.LAND, edgecolor="white", lw=0.5)
    nc.dissolve().boundary.plot(ax=ax, color=INK, lw=1)
    areal.buffers((5,)).plot(ax=ax, color=RAMP[2], alpha=0.6, edgecolor=RAMP[4], lw=1)
    offset = {2721: (0, -26), 2727: (0, 14), 8042: (0, 14), 2712: (-30, 14), 6250: (30, 14)}
    for i, code in enumerate(areal.WEST_TO_EAST, 1):
        p = areal.plants().set_index("Plant_Code").loc[code]
        ax.scatter(*p.geometry.coords[0], color=INK, marker="^", s=40, zorder=5, edgecolor="white")
        ax.annotate(f"{i}. {p.Plant_Name}", p.geometry.coords[0], xytext=offset[code], textcoords="offset points",
                    ha="center", weight="bold", bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", pad=1))
    x0, y0, x1, y1 = nc.total_bounds
    ax.set_xlim(x0 - 15000, x1 + 15000); ax.set_ylim(y0 - 15000, y1 + 25000); ax.set_aspect("equal"); _frame(ax)
    _scale(ax, 50)
    ax.set_title("Five coal-capable plants, numbered west to east (orange: 5-mile circles)")
    fig.text(0.125, 0.04, "Sources: plant locations from reference/p2_plants.csv; U.S. Census Bureau TIGER/Line 2024. "
             "NAD83 / North Carolina (EPSG:32119), north up. Author: Josh Childers.", fontsize=7, color=MUTED)
    _save(fig, "map_0_locator.png")
