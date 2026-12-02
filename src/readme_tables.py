"""Fill the tables in README.md from results/*.csv (python src/readme_tables.py)."""
import re

import pandas as pd

import paths

R = paths.RESULTS


def md(header, rows):
    line = lambda c: "| " + " | ".join(c) + " |"
    return "\n".join([line(header), "|" + "|".join(["---"] + ["---:"] * (len(header) - 1)) + "|", *map(line, rows)])


def pct(v):
    return "0%" if round(v) == 0 else f"{v:+.0f}%"


c = pd.read_csv(R / "method_comparison.csv")
bands = md(["Plant, ring", "ArcGIS", "(a) block groups", "(b) blocks", "(c) developed land", "b vs a", "c vs a"],
           [[f"{r.Plant_Name}, {r.Band}", f"{r.arcgis:,.0f}", f"{r.a_block_groups:,.0f}", f"{r.b_blocks:,.0f}",
             f"{r.c_dasymetric:,.0f}", pct(r.b_vs_a_pct), pct(r.c_vs_a_pct)] for r in c.itertuples()])
dens = md(["Plant, ring", "(a)", "(b)", "(c)", "developed", "open water"],
          [[f"{r.Plant_Name}, {r.Band}", f"{r.a_density:,.0f}", f"{r.b_density:,.0f}", f"{r.c_density:,.0f}",
            f"{r.developed_pct:.0f}%", f"{r.water_pct:.0f}%"] for r in c.itertuples()])
t = pd.read_csv(R / "five_mile_totals.csv")
totals = md(["Within 5 miles", "(a) block groups", "(b) blocks", "(c) developed land", "b vs a", "c vs a"],
            [[r.Plant_Name, f"{r.a_block_groups:,.0f}", f"{r.b_blocks:,.0f}", f"{r.c_dasymetric:,.0f}",
              pct(r.b_vs_a_pct), pct(r.c_vs_a_pct)] for r in t.itertuples()])
near = c[c["Band"] == "0-1 mi"]
sens = md(["", "(a) block groups", "(b) blocks", "(c) developed land", "(c) without class 21", "(a) vs (b)", "(c) vs (b)", "(c) without 21 vs (b)"],
          [[f"{r.Plant_Name}, 0-1 mi", f"{r.a_block_groups:,.0f}", f"{r.b_blocks:,.0f}", f"{r.c_dasymetric:,.0f}",
            f"{r.c22_no_open_space:,.0f}", pct(r.a_vs_b_pct), pct(r.c_vs_b_pct), pct(r.c22_vs_b_pct)] for r in near.itertuples()]
          + [[f"{r.Plant_Name}, within 5 mi", f"{r.a_block_groups:,.0f}", f"{r.b_blocks:,.0f}", f"{r.c_dasymetric:,.0f}",
              f"{r.c22_no_open_space:,.0f}", *(pct(100 * (v / r.b_blocks - 1)) for v in (r.a_block_groups, r.c_dasymetric, r.c22_no_open_space))]
             for r in t.itertuples()])
k = pd.read_csv(R / "one_mile_blocks.csv").merge(t[["Plant_Code", "Plant_Name"]])
k = k[k["holds_plant"]]
blk = md(["Block holding the plant, inside 1 mile", "2020 residents, whole block", "(b) people", "(c) people", "share of the ring's developed cells", "share of (c) minus (b)"],
         [[r.Plant_Name, f"{r.block_pop_2020:,.0f}", f"{r.b_people:,.0f}", f"{r.c_people:,.0f}", f"{r.developed_pct_of_ring:.0f}%",
           f"{100 * r.excess / r.ring_gap:.0f}%"] for r in k.itertuples()])
tables = []
if (R / "plant_block_buildings.csv").exists():
    f = pd.read_csv(R / "plant_block_buildings.csv").merge(t[["Plant_Code", "Plant_Name"]])
    f["no_footprint_pct"] = 100 * f["c_people_no footprint"] / f["c_people"]
    per = lambda people, n: f"{people / n:.1f}" if n else "no footprints"
    tables.append(("buildings", md(
        ["Inside 1 mile", "(b) people", "(c) people", "footprints under 500 m2", "(b) per footprint", "(c) per footprint",
         "(c) people on cells with no footprint"],
        [[f"{r.Plant_Name}, {r.where}", f"{r.b_people:,.0f}", f"{r.c_people:,.0f}", f"{r.footprints_under_500_m2:,.0f}",
          per(r.b_people, r.footprints_under_500_m2), per(r.c_people, r.footprints_under_500_m2),
          f"{r.no_footprint_pct:.0f}%"] for r in f.itertuples()])))
d = pd.read_csv(R / "demographics.csv")


def mark(v):
    return "*" if str(v) == "True" else ""


rows = []
for r in d.to_dict("records"):
    rows.append([f"{r['Plant_Name']}: {r['area']}" if r["kind"] == "circle" else f"&nbsp;&nbsp;{r['area'].replace(', North Carolina', '')}",
                 f"${r['median_income']:,.0f} ± {r['median_income_moe']:,.0f}{mark(r['median_income_differs'])}",
                 f"{r['poverty_pct']:.1f}% ± {r['poverty_pct_moe']:.1f}{mark(r['poverty_pct_differs'])}",
                 f"{r['White']:.0f}%", f"{r['Black or African American']:.0f}%", f"{r['Hispanic or Latino']:.0f}%",
                 f"{100 - r['White'] - r['Black or African American'] - r['Hispanic or Latino']:.0f}%"])
demo = md(["Area", "Median household income", "Below poverty", "White", "Black", "Hispanic", "Other or multiracial"], rows)

path = paths.PROJECT / "README.md"
text = path.read_text()
for name, table in (("bands", bands), ("density", dens), ("totals", totals), ("sensitivity", sens), ("plantblocks", blk), ("demographics", demo), *tables):
    text = re.sub(f"(<!-- {name}:start -->).*?(<!-- {name}:end -->)", lambda m: f"{m[1]}\n{table}\n{m[2]}", text, flags=re.S)
path.write_text(text)
