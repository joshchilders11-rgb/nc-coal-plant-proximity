"""Race/ethnicity, income and poverty within 3 and 5 miles, against county and state."""
import numpy as np
import pandas as pd

import areal
import blocks
import census
import stats

ACS = "2024/acs/acs5"
INCOME = [f"B19001_{i:03d}" for i in range(2, 18)]
# The top bracket is open-ended; $250,001 is the ACS top code for medians.
EDGES = np.array([0, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 75, 100, 125, 150, 200, 250.001]) * 1000
POVERTY = ["C17002_001", "C17002_002", "C17002_003"]
STATE_NAMES = {"37": "North Carolina", "51": "Virginia", "45": "South Carolina"}
HOST_COUNTY = {2721: "37045", 2727: "37035", 8042: "37169", 2712: "37145", 6250: "37145"}


def _vars(roots):
    return [r + s for r in roots for s in ("E", "M")]


def _clean(df, roots):
    for r in roots:
        # -555555555 marks an estimate controlled to have no sampling error.
        df[r + "M"] = df[r + "M"].where(df[r + "M"] >= 0, 0)
        if (df[r + "E"] < 0).any():
            raise ValueError(f"suppressed values in {r}")
    return df


def bg_table(roots, name):
    counties = sorted(set(areal.block_group_pieces()["GEOIDFQ"].str[9:14]))
    within = [(f"state:{c[:2]}", f"county:{c[2:]}") for c in counties]
    df = census.fetch(ACS, _vars(roots), "block group:*", within, name)
    df["GEOIDFQ"] = "1500000US" + df["state"] + df["county"] + df["tract"] + df["block group"]
    return _clean(df, roots)


def geography_table(roots, name):
    """Host counties and the three states."""
    by_state = {}
    for c in sorted(set(HOST_COUNTY.values())):
        by_state.setdefault(c[:2], []).append(c[2:])
    frames = [
        census.fetch(ACS, ["NAME", *_vars(roots)], "county:" + ",".join(v), [(f"state:{s}",)], f"{name}_{s}_counties")
        for s, v in by_state.items()]
    frames.append(census.fetch(ACS, ["NAME", *_vars(roots)], "state:" + ",".join(areal.STATES), [()], f"{name}_states"))
    df = pd.concat(frames, ignore_index=True)
    df["fips"] = df["state"].astype(str).str.zfill(2) + df["county"].fillna("").astype(str)
    return _clean(df, roots).set_index("fips")


def weights():
    """Share of each block group's area inside each 3- and 5-mile circle."""
    p = areal.intersect(areal.buffers((3, 5)), areal.block_groups(), ["GEOIDFQ", "BG_Area_m2"])
    p["w"] = p["piece_m2"] / p["BG_Area_m2"]
    return p[["Plant_Code", "distance", "GEOIDFQ", "w"]]


def states_reached():
    """States with any land inside each circle."""
    w = weights()
    w = w[w["w"] > 1e-6]
    return w.groupby(["Plant_Code", "distance"])["GEOIDFQ"].apply(lambda g: sorted(set(g.str[9:11]))).to_dict()


def _aggregate(df, roots, w):
    est = [float((df[r + "E"] * w).sum()) for r in roots]
    moe = [stats.moe_sum(df[r + "M"], w, df[r + "E"]) for r in roots]
    return np.array(est), np.array(moe)


def income_poverty_areas():
    inc, pov, w = bg_table(INCOME, "income_bg"), bg_table(POVERTY, "poverty_bg"), weights()
    rows = []
    for (code, d), g in w.groupby(["Plant_Code", "distance"]):
        gi, gp = g.merge(inc, on="GEOIDFQ"), g.merge(pov, on="GEOIDFQ")
        assert len(gi) == len(g) == len(gp)
        e, m = _aggregate(gi, INCOME, gi["w"])
        med, med_moe, lo, hi = stats.grouped_median_with_moe(e, m, EDGES)
        pe, pm = _aggregate(gp, POVERTY, gp["w"])
        num, num_moe = pe[1] + pe[2], np.hypot(pm[1], pm[2])
        rows.append({"Plant_Code": code, "distance": d, "median_income": med, "median_income_moe": med_moe,
                     "median_income_low": lo, "median_income_high": hi,
                     "poverty_pct": 100 * num / pe[0],
                     "poverty_pct_moe": 100 * stats.moe_proportion(num, pe[0], num_moe, pm[0])})
    return pd.DataFrame(rows)


def income_poverty_reference():
    pub = geography_table(["B19013_001"], "median_income")
    pov = geography_table(POVERTY, "poverty")
    num = pov["C17002_002E"] + pov["C17002_003E"]
    num_moe = np.hypot(pov["C17002_002M"], pov["C17002_003M"])
    return pd.DataFrame({
        "name": pub["NAME"], "median_income": pub["B19013_001E"], "median_income_moe": pub["B19013_001M"],
        "poverty_pct": 100 * num / pov["C17002_001E"],
        "poverty_pct_moe": [100 * stats.moe_proportion(n, t, a, b) for n, t, a, b in
                            zip(num, pov["C17002_001E"], num_moe, pov["C17002_001M"])]})


def median_check():
    """Interpolated medians against the published B19013 for the same places."""
    bins, pub = geography_table(INCOME, "income_bins"), geography_table(["B19013_001"], "median_income")
    rows = []
    for f, r in bins.iterrows():
        est = stats.grouped_quantile([r[c + "E"] for c in INCOME], EDGES, 0.5)
        rows.append({"name": r["NAME"], "interpolated": est, "published": pub.loc[f, "B19013_001E"]})
    out = pd.DataFrame(rows)
    out["gap_pct"] = 100 * (out["interpolated"] / out["published"] - 1)
    return out


def race_areas():
    race = blocks.race_by_block()
    groups = [c for c in race.columns if c not in ("GEOID20", "total")]
    p = blocks.cumulative_pieces().merge(race, on="GEOID20", how="left", validate="many_to_one")
    assert p["total"].notna().all() and (p["total"] == p["POP20"]).all()
    rows = []
    for (code, d), g in p.groupby(["Plant_Code", "distance"]):
        total = (g["total"] * g["share"]).sum()
        rows.append({"Plant_Code": code, "distance": d, "population_2020": total,
                     **{c: 100 * (g[c] * g["share"]).sum() / total for c in groups}})
    return pd.DataFrame(rows)


def race_reference():
    v = list(blocks.RACE)
    counties = ",".join(sorted({c[2:] for c in HOST_COUNTY.values()}))
    a = census.fetch("2020/dec/pl", ["NAME", *v], "county:" + counties, [("state:37",)], "race_counties")
    b = census.fetch("2020/dec/pl", ["NAME", *v], "state:" + ",".join(areal.STATES), [()], "race_states")
    df = pd.concat([a, b], ignore_index=True).rename(columns=blocks.RACE)
    df["fips"] = df["state"].astype(str).str.zfill(2) + df["county"].fillna("").astype(str)
    groups = [c for c in blocks.RACE.values() if c != "total"]
    for c in groups:
        df[c] = 100 * df[c] / df["total"]
    return df.rename(columns={"NAME": "name", "total": "population_2020"}).set_index("fips")[["name", "population_2020", *groups]]
