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
for name, table in (("bands", bands), ("density", dens), ("totals", totals), ("demographics", demo)):
    text = re.sub(f"(<!-- {name}:start -->).*?(<!-- {name}:end -->)", lambda m: f"{m[1]}\n{table}\n{m[2]}", text, flags=re.S)
path.write_text(text)
