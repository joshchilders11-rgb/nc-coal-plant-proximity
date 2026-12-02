# How many people live near North Carolina's coal plants, and how much does the method matter?

**Question.** How many people live within 1, 3 and 5 miles of the state's five coal-capable
power plants, and how much does the answer depend on how the population is counted?

**Answer.** Within 5 miles, three reasonable methods mostly agree. Inside 1 mile they do not.

- **5-mile totals.** Blocks differ from block groups by -19% to +9%; the land-cover method by -4% to +4%.
- **0-1 mile rings.** Blocks give 34% to 54% fewer people than block groups. The land-cover
  method gives 41% fewer at Cliffside and 54% to 167% more at the other four. These are small
  counts (35 to 1,138 people), and a 1-mile estimate from any of these methods should not be quoted as a precise number.
- **Not every difference runs the same way.** For Roxboro's 1-3 mile ring, blocks give 38% more.

![Estimated residents by plant, ring and method](figures/method_comparison.png)

## Data

| Data | Source |
|---|---|
| Plant locations | `reference/p2_plants.csv`, exported from the GIS 510 project (the layout credits EIA-860). The original `NC_CoalPlants_2025.csv` was not available; these are the same points as exported from ArcGIS |
| Population, method (a) and (c) | ACS 2020-2024 five-year, table B01003, block groups; TIGER/Line 2024 block groups for NC, VA and SC |
| Population, method (b), and race | 2020 Census (PL 94-171), blocks; TIGER/Line 2020 blocks |
| Land cover | **Annual NLCD, Collection 1.2, year 2025**, 30 m, from MRLC's web coverage service on the native grid (retrieved 2026-12-02; [doi:10.5066/P94UXNTS](https://doi.org/10.5066/P94UXNTS)) |
| Income and poverty | ACS 2020-2024, tables B19001, B19013 and C17002 |

The raw shapefiles and the NLCD windows are not in the repository; the sources above are public.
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
  nothing here justifies a particular set of unequal ones.

### Matching the ArcGIS result

`tests/test_reproduction.py` fails if any of the 15 populations or 15 densities is more than 1% from
`reference/p2_bands.csv`. All pass; the largest gap is 0.12%, about what the straight segments ArcGIS uses to draw circles would cause. Two
deliberate mistakes (the wrong area in the denominator, and leaving out VA and SC) make the test fail, as they should.

| ArcGIS Pro model | ArcGIS Pro layout | Python |
|---|---|---|
| <img src="../reference/p2_model.svg" width="300" alt="ArcGIS model diagram"> | <img src="../reference/p2_layout.png" width="300" alt="ArcGIS layout"> | <img src="figures/map_0_locator.png" width="300" alt="Python locator map"> |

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

**Why 0-1 mile is different.** NLCD calls the power plant itself developed, so developed land alone would place
people on it. Within a mile, 74% of the developed cells at Cliffside and 37% at Roxboro are in 2020 blocks where nobody
lives. Method (c) gives those cells nobody, which takes Cliffside's estimate from 557 to 192 and Roxboro's from 224 to 170.
At Marshall, Belews Creek and Mayo only 2-4% of the developed cells are in empty blocks, so the correction barely changes
them. Their estimates stay 54% to 167% above method (a), and this analysis does not establish why.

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

- **No method is the truth.** There is no head count for these circles, so this shows how far the methods differ, not which is right.
- **Area weighting assumes people are spread evenly** across each block group, which is least true where most of it is lake, forest or plant site.
- **Developed land is not housing.** Roads and industry count as developed wherever their block has any residents.
  Roads are visible on the maps.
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

## Run it

```bash
pip install -r requirements.txt
export CENSUS_API_KEY=your-key      # only needed if data/*.csv is missing
python -m pytest tests
python src/run.py && python src/readme_tables.py
```

Put the TIGER/Line block group folders and the B01003 download in `../reference/`, and the three
`tl_2020_*_tabblock20.zip` files in `data/raw/`.
