# How many people live near North Carolina's coal plants, and how much does the method matter?

<!-- inshort:start -->
## In short

![Estimated residents by plant, ring and method](figures/method_comparison.png)

- **The question.** How many people live within 1, 3 and 5 miles of North Carolina's five coal-capable power plants, and does the answer change with the way people are counted?
- **The answer.** Within 5 miles, 2,501 to 35,171 people per plant by 2020 Census blocks, and the block-group estimate is never more than 19% from that count. Inside 1 mile the methods part: at Mayo a land-cover method gives 457 residents where the census blocks count 78, about six times as many.
- **Why it matters.** A count of people living close to a plant is only as good as the method behind it, and the closest ring is where the methods disagree most. The likely reason the land-cover method runs high there: it treats the plant site as developed land where people live.

[Read the details](#the-answer-in-more-detail), or skip to the [maps](#maps).
<!-- inshort:end -->

## The answer in more detail

Within 5 miles, three reasonable methods mostly agree. Inside 1 mile they do not.

- **5-mile totals.** Blocks differ from block groups by -19% to +9%; the land-cover method by -4% to +4%.
- **Inside 1 mile, blocks are the benchmark here,** because they are
  the only one of the three whose counts come from areas that small. Against blocks, block groups are 51% to 119% high, and the land-cover method is 10% low at Cliffside and
  133% to 484% high at the other four. **At those four the land-cover method is further from blocks than plain block groups are.** It puts people on the
  power plants ([why](#why-the-land-cover-method-misses-inside-1-mile)). Giving developed open space zero weight makes it worse.
  The counts are small (35 to 1,138 people), so none should be quoted as a precise number.
- **Not every difference runs the same way.** For Roxboro's 1-3 mile ring, blocks give 38% more.

## Data

| Data | Source |
|---|---|
| Plant locations | `reference/p2_plants.csv`, exported from the GIS 510 project (the layout credits EIA-860). The original `NC_CoalPlants_2025.csv` was not available; these are the same points as exported from ArcGIS |
| Population, method (a) and (c) | ACS 2020-2024 five-year, table B01003, block groups; TIGER/Line 2024 block groups for NC, VA and SC |
| Population, method (b), and race | 2020 Census (PL 94-171), blocks; TIGER/Line 2020 blocks |
| Land cover | **Annual NLCD, Collection 1.2, year 2025**, 30 m, from MRLC's web coverage service on the native grid (retrieved 2026-12-02; [doi:10.5066/P94UXNTS](https://doi.org/10.5066/P94UXNTS)) |
| Income and poverty | ACS 2020-2024, tables B19001, B19013 and C17002 |
| Building footprints (check inside 1 mile only) | [Microsoft US Building Footprints](https://github.com/microsoft/USBuildingFootprints), North Carolina file, retrieved 2026-12-02. Contains information from Microsoft US Building Footprints, made available under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/) |

The raw shapefiles, the NLCD windows and the building footprints are not in the repository; the sources above are public.
Census API answers are cached in `data/`.

## Method

Everything is measured in NAD83 / North Carolina (EPSG:32119). The rings do not overlap: 0-1, 1-3 and 3-5 miles.

- **(a) Block groups, area-weighted.** This repeats the ArcGIS Pro model. Each block group's area is
  measured before the intersect. A piece gets population × piece area ÷ block group area.
  Density divides by the whole ring, land and water.
- **(b) Blocks, area-weighted.** The same arithmetic with 2020 Census blocks, which are much smaller. This is also an
  older population count, so (b) minus (a) mixes a method change with a date change.
- **(c) Developed land only.** Each block group's ACS population is spread evenly over its NLCD cells in
  classes 21-24 (**weight 1 for each**) and nowhere else (**weight 0**, including open water). Developed cells whose
  center is in a 2020 block with no residents also get **weight 0**. The 21-24 weights are deliberately equal:
  nothing here justifies a particular set of unequal ones. A sensitivity check repeats (c) with class 21 at weight 0.

### Matching the ArcGIS result

`tests/test_reproduction.py` fails if any of the 15 populations or 15 densities is more than 1% from
`reference/p2_bands.csv`. All pass; the largest gap is 0.12%, about what the straight segments ArcGIS uses to draw circles would cause. Two
deliberate mistakes (the wrong area in the denominator, and leaving out VA and SC) make the test fail, as they should.

| ArcGIS Pro model | ArcGIS Pro layout | Python |
|---|---|---|
| <img src="reference/p2_model.svg" width="300" alt="ArcGIS model diagram"> | <img src="reference/p2_layout.png" width="300" alt="ArcGIS layout"> | <img src="figures/map_0_locator.png" width="300" alt="Python locator map"> |

## Results

### Residents by ring

<!-- bands:start -->
| Plant, ring | ArcGIS | (a) block groups | (b) blocks | (c) developed land | b vs a | c vs a |
|---|---:|---:|---:|---:|---:|---:|
| Cliffside (Rogers), 0-1 mi | 326 | 326 | 213 | 192 | -35% | -41% |
| Cliffside (Rogers), 1-3 mi | 3,446 | 3,449 | 2,602 | 2,785 | -25% | -19% |
| Cliffside (Rogers), 3-5 mi | 8,618 | 8,624 | 8,054 | 8,895 | -7% | +3% |
| Marshall, 0-1 mi | 737 | 738 | 489 | 1,138 | -34% | +54% |
| Marshall, 1-3 mi | 9,229 | 9,235 | 7,525 | 7,845 | -19% | -15% |
| Marshall, 3-5 mi | 25,006 | 25,027 | 27,156 | 27,585 | +9% | +10% |
| Belews Creek, 0-1 mi | 72 | 72 | 46 | 137 | -36% | +91% |
| Belews Creek, 1-3 mi | 2,129 | 2,131 | 1,734 | 1,766 | -19% | -17% |
| Belews Creek, 3-5 mi | 7,589 | 7,596 | 7,704 | 7,865 | +1% | +4% |
| Roxboro, 0-1 mi | 68 | 68 | 35 | 170 | -49% | +148% |
| Roxboro, 1-3 mi | 817 | 817 | 1,130 | 942 | +38% | +15% |
| Roxboro, 3-5 mi | 2,442 | 2,443 | 2,467 | 2,296 | +1% | -6% |
| Mayo, 0-1 mi | 171 | 171 | 78 | 457 | -54% | +167% |
| Mayo, 1-3 mi | 1,014 | 1,014 | 746 | 840 | -26% | -17% |
| Mayo, 3-5 mi | 1,900 | 1,902 | 1,676 | 1,750 | -12% | -8% |
<!-- bands:end -->

### Within 5 miles

<!-- totals:start -->
| Within 5 miles | (a) block groups | (b) blocks | (c) developed land | b vs a | c vs a |
|---|---:|---:|---:|---:|---:|
| Cliffside (Rogers) | 12,399 | 10,870 | 11,872 | -12% | -4% |
| Marshall | 35,000 | 35,171 | 36,567 | 0% | +4% |
| Belews Creek | 9,799 | 9,484 | 9,768 | -3% | 0% |
| Roxboro | 3,329 | 3,632 | 3,409 | +9% | +2% |
| Mayo | 3,087 | 2,501 | 3,048 | -19% | -1% |
<!-- totals:end -->

### Residents per square mile, and what is in the ring

<!-- density:start -->
| Plant, ring | (a) | (b) | (c) | developed | open water |
|---|---:|---:|---:|---:|---:|
| Cliffside (Rogers), 0-1 mi | 104 | 68 | 61 | 27% | 3% |
| Cliffside (Rogers), 1-3 mi | 137 | 104 | 111 | 12% | 1% |
| Cliffside (Rogers), 3-5 mi | 172 | 160 | 177 | 16% | 1% |
| Marshall, 0-1 mi | 235 | 156 | 362 | 42% | 10% |
| Marshall, 1-3 mi | 367 | 299 | 312 | 29% | 33% |
| Marshall, 3-5 mi | 498 | 540 | 549 | 37% | 19% |
| Belews Creek, 0-1 mi | 23 | 15 | 44 | 25% | 22% |
| Belews Creek, 1-3 mi | 85 | 69 | 70 | 10% | 16% |
| Belews Creek, 3-5 mi | 151 | 153 | 156 | 16% | 2% |
| Roxboro, 0-1 mi | 22 | 11 | 54 | 33% | 27% |
| Roxboro, 1-3 mi | 33 | 45 | 37 | 11% | 15% |
| Roxboro, 3-5 mi | 49 | 49 | 46 | 8% | 4% |
| Mayo, 0-1 mi | 54 | 25 | 145 | 21% | 13% |
| Mayo, 1-3 mi | 40 | 30 | 33 | 7% | 10% |
| Mayo, 3-5 mi | 38 | 33 | 35 | 6% | 2% |
<!-- density:end -->

### Why the land-cover method misses inside 1 mile

Within a mile of a plant, the 2020 blocks in (b) are treated as the benchmark. A block's count was made at addresses inside that block. Method (c) starts from block groups that reach miles past the ring and decides where
in them people are by land cover alone. Blocks are a benchmark and not the truth: they are from 2020, they carry privacy
noise, and they are split by area at the ring's edge.

**Where they disagree.** At Marshall, Belews Creek, Roxboro and Mayo, (c) is more than double the block count, and at Roxboro and Mayo
nearly five times or more. At Cliffside (c) is 10% below.

**The likely reason: (c) reads the power plant as housing.** NLCD calls the plant site, parking lots and roads developed, and
(c) spreads people evenly over developed cells. It gives nobody to blocks with no residents, which catches Cliffside's
plant (it stands in an empty block, as do 74% of the ring's developed cells). The other four plants stand in a block that has
residents (4 to 151), so the rule does not catch them. That one block supplies 55% to 95% of the net gap between (c) and (b):

<!-- plantblocks:start -->
| Block holding the plant, inside 1 mile | 2020 residents, whole block | (b) people | (c) people | share of the ring's developed cells | share of (c) minus (b) |
|---|---:|---:|---:|---:|---:|
| Marshall | 4 | 4 | 361 | 36% | 55% |
| Belews Creek | 68 | 41 | 106 | 78% | 71% |
| Roxboro | 6 | 3 | 98 | 58% | 70% |
| Mayo | 151 | 75 | 436 | 87% | 95% |
<!-- plantblocks:end -->

**Sensitivity check: class 21 (developed open space) at zero weight.** This moves (c) further from blocks in every 0-1 mile ring,
including Cliffside, which goes from 10% below to 43% above. The likely reason is where class 21 is. In the block groups
that reach each ring, it is 52% to 76% of the developed cells outside the ring and 14% to 50% of those inside it. Developed land
in the rings is therefore weighted to classes 22-24. The [NLCD legend](https://www.mrlc.gov/data/legends/national-land-cover-database-class-legend-and-description)
says class 21 most commonly includes large-lot single-family housing, so dropping it takes weight away from homes and leaves it on the plant. Within 5 miles the choice matters much less for the totals.

<!-- sensitivity:start -->
|  | (a) block groups | (b) blocks | (c) developed land | (c) without class 21 | (a) vs (b) | (c) vs (b) | (c) without 21 vs (b) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cliffside (Rogers), 0-1 mi | 326 | 213 | 192 | 305 | +53% | -10% | +43% |
| Marshall, 0-1 mi | 738 | 489 | 1,138 | 1,382 | +51% | +133% | +183% |
| Belews Creek, 0-1 mi | 72 | 46 | 137 | 213 | +57% | +198% | +365% |
| Roxboro, 0-1 mi | 68 | 35 | 170 | 373 | +96% | +387% | +970% |
| Mayo, 0-1 mi | 171 | 78 | 457 | 1,074 | +119% | +484% | +1274% |
| Cliffside (Rogers), within 5 mi | 12,399 | 10,870 | 11,872 | 11,356 | +14% | +9% | +4% |
| Marshall, within 5 mi | 35,000 | 35,171 | 36,567 | 35,861 | 0% | +4% | +2% |
| Belews Creek, within 5 mi | 9,799 | 9,484 | 9,768 | 10,241 | +3% | +3% | +8% |
| Roxboro, within 5 mi | 3,329 | 3,632 | 3,409 | 3,443 | -8% | -6% | -5% |
| Mayo, within 5 mi | 3,087 | 2,501 | 3,048 | 3,138 | +23% | +22% | +26% |
<!-- sensitivity:end -->

The date of the count also differs: (b) is 2020 and (c) spreads 2020-2024 ACS people. The size of that effect inside 1 mile
was not separated, but it is unlikely to explain hundreds of people in a block where the census counted four. Values are in
`results/method_comparison.csv` and `results/one_mile_blocks.csv`.

**Building footprints: a partial check, not a confirmation.** Microsoft's US Building Footprints were laid over the same cells.
A footprint says nothing about what a building is used for, and no parcel data was used, so this cannot show that (c) puts
people on the plant's own property. It can show whether (c) gives a plant block many more people per building than the rest
of the circle. Footprints under 500 m2 are counted as a rough stand-in for buildings that could be homes. That cutoff is a
choice, not a building type.

<!-- buildings:start -->
| Inside 1 mile | (b) people | (c) people | footprints under 500 m2 | (b) per footprint | (c) per footprint | (c) people on cells with no footprint |
|---|---:|---:|---:|---:|---:|---:|
| Marshall, plant block | 4 | 361 | 35 | 0.1 | 10.3 | 87% |
| Marshall, rest of the 1-mile circle | 485 | 777 | 276 | 1.8 | 2.8 | 77% |
| Belews Creek, plant block | 41 | 106 | 51 | 0.8 | 2.1 | 90% |
| Belews Creek, rest of the 1-mile circle | 5 | 31 | 0 | no footprints | no footprints | 100% |
| Roxboro, plant block | 3 | 98 | 27 | 0.1 | 3.6 | 89% |
| Roxboro, rest of the 1-mile circle | 31 | 72 | 41 | 0.8 | 1.7 | 95% |
| Mayo, plant block | 75 | 436 | 32 | 2.3 | 13.6 | 93% |
| Mayo, rest of the 1-mile circle | 3 | 21 | 0 | no footprints | no footprints | 100% |
<!-- buildings:end -->

- **Marshall and Roxboro: consistent with the plant-block reading.** In the plant block (c) gives 10.3 and 3.6 people per
  small footprint, against 2.8 and 1.7 in the rest of the circle. The 2020 blocks give 0.1 in both plant blocks.
- **Belews Creek and Mayo: no comparison possible.** The rest of each circle has no footprints at all, so there is
  nothing to compare the plant block with.
- **"No footprint" does not separate plant land from homes.** In the plant blocks 87% to 93% of (c)'s people are on cells
  that touch no footprint, but so are 77% to 100% in the rest of the circle. NLCD cells are 30 m and most developed cells
  are roads, yards and open space.
- **The footprints are from different years.** Marshall's are from imagery of November and December 2019, Belews Creek's from May 2019
  and Roxboro's from October 2018. Mayo is outside Microsoft's 2019-2020 update area, and its footprints carry no capture date; Microsoft says
  footprints outside that area come from older imagery, about 2012 on average.
- Values are in `results/plant_block_buildings.csv`. The footprint file is not in the repository (see Data).

### Race, income and poverty (3- and 5-mile circles)

The whole circle is used here, not rings. Race and ethnicity are 2020 Census blocks, area-weighted; White, Black and
other groups are non-Hispanic. Income and poverty are ACS 2020-2024 block groups, area-weighted, with approximate
90% margins of error. Each circle is followed by the plant's county and every state the circle reaches. **An asterisk means the
gap from the circle is larger than the approximate margin of error of the difference.**

<!-- demographics:start -->
| Area | Median household income | Below poverty | White | Black | Hispanic | Other or multiracial |
|---|---:|---:|---:|---:|---:|---:|
| Cliffside (Rogers): Within 3 mi | $59,388 ± 7,131 | 7.7% ± 2.3 | 86% | 3% | 6% | 6% |
| &nbsp;&nbsp;Cleveland County | $58,534 ± 2,730 | 16.6% ± 1.9* | 71% | 20% | 4% | 5% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2* | 60% | 20% | 11% | 9% |
| &nbsp;&nbsp;South Carolina | $69,324 ± 570* | 14.1% ± 0.2* | 62% | 25% | 7% | 6% |
| Cliffside (Rogers): Within 5 mi | $59,409 ± 6,540 | 10.5% ± 2.6 | 83% | 5% | 6% | 5% |
| &nbsp;&nbsp;Cleveland County | $58,534 ± 2,730 | 16.6% ± 1.9* | 71% | 20% | 4% | 5% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2 | 60% | 20% | 11% | 9% |
| &nbsp;&nbsp;South Carolina | $69,324 ± 570* | 14.1% ± 0.2* | 62% | 25% | 7% | 6% |
| Marshall: Within 3 mi | $124,804 ± 12,664 | 4.2% ± 1.5 | 89% | 2% | 4% | 5% |
| &nbsp;&nbsp;Catawba County | $67,864 ± 2,779* | 12.7% ± 1.2* | 72% | 8% | 11% | 9% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2* | 60% | 20% | 11% | 9% |
| Marshall: Within 5 mi | $123,624 ± 8,826 | 4.1% ± 1.2 | 86% | 3% | 5% | 7% |
| &nbsp;&nbsp;Catawba County | $67,864 ± 2,779* | 12.7% ± 1.2* | 72% | 8% | 11% | 9% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2* | 60% | 20% | 11% | 9% |
| Belews Creek: Within 3 mi | $59,824 ± 18,223 | 21.1% ± 16.7 | 77% | 11% | 5% | 6% |
| &nbsp;&nbsp;Stokes County | $62,969 ± 2,276 | 11.2% ± 1.9 | 89% | 4% | 3% | 4% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324 | 13.0% ± 0.2 | 60% | 20% | 11% | 9% |
| Belews Creek: Within 5 mi | $70,094 ± 10,512 | 14.8% ± 8.0 | 81% | 10% | 4% | 5% |
| &nbsp;&nbsp;Stokes County | $62,969 ± 2,276 | 11.2% ± 1.9 | 89% | 4% | 3% | 4% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324 | 13.0% ± 0.2 | 60% | 20% | 11% | 9% |
| Roxboro: Within 3 mi | $99,940 ± 20,376 | 7.0% ± 3.5 | 70% | 23% | 2% | 5% |
| &nbsp;&nbsp;Person County | $63,300 ± 6,412* | 17.5% ± 2.8* | 64% | 25% | 6% | 5% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2* | 60% | 20% | 11% | 9% |
| Roxboro: Within 5 mi | $91,050 ± 12,963 | 6.1% ± 2.2 | 74% | 19% | 3% | 4% |
| &nbsp;&nbsp;Person County | $63,300 ± 6,412* | 17.5% ± 2.8* | 64% | 25% | 6% | 5% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2* | 60% | 20% | 11% | 9% |
| &nbsp;&nbsp;Virginia | $93,170 ± 458 | 9.9% ± 0.2* | 59% | 18% | 11% | 13% |
| Mayo: Within 3 mi | $56,507 ± 11,507 | 14.2% ± 4.6 | 61% | 27% | 3% | 9% |
| &nbsp;&nbsp;Person County | $63,300 ± 6,412 | 17.5% ± 2.8 | 64% | 25% | 6% | 5% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2 | 60% | 20% | 11% | 9% |
| &nbsp;&nbsp;Virginia | $93,170 ± 458* | 9.9% ± 0.2 | 59% | 18% | 11% | 13% |
| Mayo: Within 5 mi | $55,235 ± 11,360 | 15.1% ± 4.9 | 65% | 25% | 3% | 8% |
| &nbsp;&nbsp;Person County | $63,300 ± 6,412 | 17.5% ± 2.8 | 64% | 25% | 6% | 5% |
| &nbsp;&nbsp;North Carolina | $72,388 ± 324* | 13.0% ± 0.2 | 60% | 20% | 11% | 9% |
| &nbsp;&nbsp;Virginia | $93,170 ± 458* | 9.9% ± 0.2* | 59% | 18% | 11% | 13% |
<!-- demographics:end -->

- **Marshall** stands apart: median income within 5 miles is about $124,000 and poverty about 4%, against $68,000 and 13% in Catawba County.
- **Cliffside** has lower poverty than Cleveland County (asterisk), and its income is not distinguishable from the county's.
- **Roxboro** has higher income and lower poverty than Person County.
- **Belews Creek and Mayo** are not distinguishable from their counties. Margins are wide: Belews Creek poverty within 3 miles is 21% ± 17.
- These are comparisons between places. They say nothing about exposure or about why people live where they do.

## Maps

West to east, as in the original report.

![Locator](figures/map_0_locator.png)
![Cliffside](figures/map_1_cliffside.png)
![Marshall](figures/map_2_marshall.png)
![Belews Creek](figures/map_3_belews.png)
![Roxboro](figures/map_4_roxboro.png)
![Mayo](figures/map_5_mayo.png)

## Limitations

- **No method is the truth.** There is no head count for these circles. Blocks are used as the benchmark inside 1 mile because
  they are the closest thing to one. Beyond 1 mile the comparison shows how far the methods differ, not which is right.
- **Area weighting assumes people are spread evenly** across each block group, which is least true where most of it is lake, forest or plant site.
- **Developed land is not housing.** Roads and industry count as developed wherever their block has any residents.
  Roads are visible on the maps. This is why (c) should not be used inside 1 mile of a plant.
- **Method (c) mixes dates.** It spreads ACS 2020-2024 people using 2020 blocks to find the empty ones, so a block
  settled since 2020 is treated as empty.
- **2020 block counts include noise** that the Census Bureau adds to protect privacy. It matters most for small areas and small race groups.
- **Margins of error are approximate.** They use the Census Bureau's formulas for sums and proportions, which ignore covariance between
  block groups, and area weighting adds error they do not measure. They also do not cover the ring's own overlap with its county.
- **Median income** comes from income brackets by straight-line interpolation. On counties and states with a
  published median it lands within 1.4% (`results/median_income_check.csv`). The top bracket ($200,000 and over) is
  treated as ending at $250,001.
- **"Its county" is the plant's county** in the plant table. Several circles reach others: 45% of Cliffside's
  5-mile area is in Rutherford County and 38% in Cleveland; 37% of Marshall's is in Lincoln.

## How to reproduce

Python 3.12 (the results here were made with 3.12.13).

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests
```

A fresh clone has the code, the result tables, the figures and the cached Census API answers
(`data/*.csv`), but not the large downloads. Without them 38 tests are skipped and say so; the other
27 run. To rerun the whole analysis, fetch these first:

| Put here | What | Where to get it |
|---|---|---|
| `reference/tl_2024_37_bg/`, `reference/tl_2024_45_bg/`, `reference/tl_2024_51_bg/` | TIGER/Line 2024 block groups for NC, SC and VA, unzipped (each folder holds `tl_2024_37_bg.shp` and so on) | `https://www2.census.gov/geo/tiger/TIGER2024/BG/` |
| `reference/ACSDT5Y2024.B01003_<date>/` | ACS 2020-2024 five-year table B01003 for block groups in the three states, as downloaded and unzipped from data.census.gov (the folder name starts `ACSDT5Y2024.B01003`) | `https://data.census.gov/` |
| `data/raw/tl_2020_37_tabblock20.zip`, `data/raw/tl_2020_45_tabblock20.zip`, `data/raw/tl_2020_51_tabblock20.zip` | TIGER/Line 2020 blocks, left zipped | `https://www2.census.gov/geo/tiger/TIGER2020/TABBLOCK20/` |
| `data/raw/nlcd2025_2712.tif`, `nlcd2025_2721.tif`, `nlcd2025_2727.tif`, `nlcd2025_6250.tif`, `nlcd2025_8042.tif` | Annual NLCD 2025 windows, one per plant | Nothing to do: `run.py` fetches each window from MRLC's web coverage service the first time |
| `data/raw/ms_buildings_near_plants.gpkg` (optional) | Building footprints for the check inside 1 mile | Download `NorthCarolina.geojson.zip` from the Microsoft link under Data, then run `buildings.extract("<path to the zip>")` from `src/`. Without it `run.py` skips that check |

Then, in order:

```bash
export CENSUS_API_KEY=your-key      # only needed if a data/*.csv file is missing; the key is never written to a file
python src/run.py                   # all three methods, result tables, figures
python src/readme_tables.py         # rewrites the generated tables in this README
python -m pytest tests              # now nothing is skipped
```

## Data sources and licenses

The code is under the MIT License (`LICENSE`). The result tables, figures and reference tables I made
are under CC BY 4.0 (`LICENSE-data`). Third-party data keeps its own terms and is not relicensed here:

- **U.S. Census Bureau**: 2020 Census counts, American Community Survey 2020-2024 estimates and
  TIGER/Line boundaries. The Census API answers cached in `data/` are Census data.
- **Annual NLCD land cover** (U.S. Geological Survey, MRLC): cited by DOI under Data.
- **Microsoft US Building Footprints**: Open Database License (ODbL), as noted under Data. The
  footprints themselves are not in the repository.
- **U.S. Energy Information Administration, Form EIA-860**: the plant locations in
  `reference/p2_plants.csv` are credited to EIA-860 on the original layout.

`maintenance/count_signed_urls.sh` checks that no signed storage address is in the history; this
project reads none, so its count is 0.
