"""Census API calls. Set CENSUS_API_KEY; answers are cached in data/ as CSV."""
import os
import time

import pandas as pd
import requests

import paths

API = "https://api.census.gov/data"


def fetch(dataset, variables, geo, within, name):
    path = paths.PROJECT / "data" / f"{name}.csv"
    if path.exists():
        return pd.read_csv(path, dtype={c: str for c in ("state", "county", "tract", "block", "block group")})
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        raise RuntimeError("Set CENSUS_API_KEY (free from census.gov) to download " + name)
    frames = []
    for w in within:
        params = [("get", ",".join(variables)), ("for", geo), *[("in", p) for p in w], ("key", key)]
        for attempt in range(6):
            try:
                r = requests.get(f"{API}/{dataset}", params=params, timeout=180)
                break
            except requests.RequestException as e:
                kind = type(e).__name__     # the message and URL hold the key, so drop them
                time.sleep(5 * (attempt + 1))
        else:
            raise RuntimeError(f"Census API unreachable for {name}: {kind}") from None
        if r.status_code != 200:
            raise RuntimeError(f"Census API answered {r.status_code} for {name}")
        rows = r.json()
        frames.append(pd.DataFrame(rows[1:], columns=rows[0]))
    out = pd.concat(frames, ignore_index=True)
    for v in variables:
        if v not in ("NAME", "GEO_ID"):
            out[v] = pd.to_numeric(out[v])
    out.to_csv(path, index=False)
    return out
