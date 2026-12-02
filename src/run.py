"""Build every table and figure: python src/run.py"""
import pandas as pd

import areal
import blocks
import buildings
import dasymetric
import demographics as dem
import figures
import paths

ORDER = {c: i for i, c in enumerate(areal.WEST_TO_EAST)}


def west_to_east(df):
    return df.sort_values(["Plant_Code", "distance"], key=lambda s: s.map(ORDER) if s.name == "Plant_Code" else s)


def comparison():
    ref = pd.read_csv(paths.REFERENCE / "p2_bands.csv", encoding="utf-8-sig")
    out = areal.area_weighted_block_groups().rename(
        columns={"SUM_Pop_Est": "a_block_groups", "Density_sqmi": "a_density"})
    out = out.merge(ref[["Plant_Code", "distance", "SUM_Pop_Est"]].rename(columns={"SUM_Pop_Est": "arcgis"}))
    for tag, df in (("b_blocks", blocks.area_weighted_blocks()), ("c_dasymetric", dasymetric.dasymetric()),
                    ("c22_no_open_space", dasymetric.dasymetric(dasymetric.NO_OPEN_SPACE))):
        out = out.merge(df[["Plant_Code", "distance", "SUM_Pop_Est", "Density_sqmi"]].rename(
            columns={"SUM_Pop_Est": tag, "Density_sqmi": tag.split("_")[0] + "_density"}))
        out[tag.split("_")[0] + "_vs_a_pct"] = 100 * (out[tag] / out["a_block_groups"] - 1)
    for tag in ("a_block_groups", "c_dasymetric", "c22_no_open_space"):
        out[tag.split("_")[0] + "_vs_b_pct"] = 100 * (out[tag] / out["b_blocks"] - 1)
    out = out.merge(dasymetric.land_shares()).merge(dasymetric.empty_block_share())
    return west_to_east(out)


def totals(c):
    cols = ["a_block_groups", "b_blocks", "c_dasymetric", "c22_no_open_space"]
    t = c.groupby(["Plant_Code", "Plant_Name"])[cols].sum().reset_index()
    t["b_vs_a_pct"] = 100 * (t["b_blocks"] / t["a_block_groups"] - 1)
    t["c_vs_a_pct"] = 100 * (t["c_dasymetric"] / t["a_block_groups"] - 1)
    t["c22_vs_a_pct"] = 100 * (t["c22_no_open_space"] / t["a_block_groups"] - 1)
    return t.sort_values("Plant_Code", key=lambda s: s.map(ORDER))


def demographics_table():
    """Each circle followed by its host county and every state its ring reaches."""
    areas = dem.income_poverty_areas().merge(dem.race_areas())
    ref = dem.income_poverty_reference().join(dem.race_reference().drop(columns="name"))
    names = areal.plants().set_index("Plant_Code")["Plant_Name"]
    reached, rows = dem.states_reached(), []
    for code in areal.WEST_TO_EAST:
        for d in (3, 5):
            a = areas[(areas["Plant_Code"] == code) & (areas["distance"] == d)].iloc[0]
            rows.append({"Plant_Code": code, "Plant_Name": names[code], "distance": d,
                         "area": f"Within {d} mi", "kind": "circle", **a.drop(["Plant_Code", "distance"])})
            county = dem.HOST_COUNTY[code]
            for fips, kind in [(county, "county"), *[(s, "state") for s in reached[(code, d)]]]:
                r = ref.loc[fips]
                row = {"Plant_Code": code, "Plant_Name": names[code], "distance": d,
                       "area": r["name"], "kind": kind, **r.drop("name")}
                for m in ("median_income", "poverty_pct"):
                    # Rough test only: the circle sits partly inside the place it is compared with.
                    row[f"{m}_differs"] = abs(a[m] - r[m]) > (a[m + "_moe"] ** 2 + r[m + "_moe"] ** 2) ** 0.5
                rows.append(row)
    return pd.DataFrame(rows)


def main():
    paths.RESULTS.mkdir(exist_ok=True)
    paths.FIGURES.mkdir(exist_ok=True)
    c = comparison()
    c.to_csv(paths.RESULTS / "method_comparison.csv", index=False, float_format="%.3f")
    dasymetric.plant_blocks().to_csv(paths.RESULTS / "one_mile_blocks.csv", index=False, float_format="%.3f")
    try:
        buildings.plant_block_table().to_csv(paths.RESULTS / "plant_block_buildings.csv", index=False, float_format="%.3f")
    except FileNotFoundError as e:
        print(f"Skipped the building check: {e}")
    t = totals(c)
    t.to_csv(paths.RESULTS / "five_mile_totals.csv", index=False, float_format="%.3f")
    d = demographics_table()
    d.to_csv(paths.RESULTS / "demographics.csv", index=False, float_format="%.3f")
    dem.median_check().to_csv(paths.RESULTS / "median_income_check.csv", index=False, float_format="%.2f")
    figures.method_chart(c)
    figures.locator()
    for code in areal.WEST_TO_EAST:
        figures.plant_map(code, c)
    print(c.round(1).to_string()); print(t.round(1).to_string()); print(d.round(1).to_string())


if __name__ == "__main__":
    main()
