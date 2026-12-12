"""Small checks on the other two methods and on the margin-of-error arithmetic."""
import numpy as np
import pytest

import areal
import blocks
import dasymetric
import stats


def test_all_population_goes_to_developed_cells():
    # One block group of 100 people: 4 developed cells (2 in the ring), 6 water cells (all in the ring).
    land = np.array([[21, 22, 23, 24, 11], [11, 11, 11, 11, 11]])
    zone = np.ones_like(land)
    ring = np.array([[1, 1, 0, 0, 1], [1, 1, 1, 1, 1]])
    got = dasymetric.allocate(land, zone, ring, {1: 100})
    assert got == pytest.approx({(1, 1): 50.0})


def test_barren_crops_and_open_water_get_nobody():
    land = np.array([[11, 31, 41, 52, 71, 81, 82, 90, 95, 21]])
    zone = np.ones_like(land)
    ring = np.array([[1, 1, 1, 1, 1, 1, 1, 1, 1, 0]])
    assert dasymetric.allocate(land, zone, ring, {1: 100}) == {}


def test_block_group_without_developed_cells_is_refused():
    land = np.array([[11, 41]])
    with pytest.raises(ValueError, match="no developed cells"):
        dasymetric.allocate(land, np.ones_like(land), np.ones_like(land), {1: 10})


def test_developed_cells_in_empty_blocks_get_nobody():
    # 4 developed cells; the first is in a 2020 block with no residents, so the other 3 share 90 people.
    land = np.array([[21, 22, 23, 24]])
    ring = np.array([[1, 1, 3, 0]])
    empty = np.array([[True, False, False, False]])
    got = dasymetric.allocate(land, np.ones_like(land), ring, {1: 90}, empty)
    assert got == pytest.approx({(1, 1): 30.0, (1, 3): 30.0})


def test_block_group_whose_developed_cells_are_all_empty_is_refused():
    land = np.array([[21, 22]])
    with pytest.raises(ValueError, match="no developed cells"):
        dasymetric.allocate(land, np.ones_like(land), np.ones_like(land), {1: 10}, np.array([[True, True]]))


@pytest.mark.needs_raw
def test_empty_block_mask_covers_whole_block_groups_not_just_the_rings():
    # Every block group's denominator is counted in full, so empty blocks outside the rings must be masked too.
    code = areal.WEST_TO_EAST[0]
    land, transform, crs, bg = dasymetric.plant_window(code)
    mask = dasymetric.empty_block_mask(code)
    assert mask.shape == land.shape
    outside = ~dasymetric.burn_rings(code)
    assert mask[outside].any()


def test_moe_of_a_sum():
    assert stats.moe_sum([3, 4]) == pytest.approx(5)
    assert stats.moe_sum([10, 10], weights=[0.3, 0.4]) == pytest.approx(5)


def test_moe_of_proportion_uses_ratio_formula_when_root_is_negative():
    # Census formula: sqrt(MOEn^2 - p^2 MOEd^2)/D; falls back to + when negative.
    assert stats.moe_proportion(50, 100, 10, 10) == pytest.approx(np.sqrt(100 - 0.25 * 100) / 100)
    assert stats.moe_proportion(90, 100, 5, 10) == pytest.approx(np.sqrt(25 + 0.81 * 100) / 100)


def test_interpolated_median():
    # 10 households in [0,10k), 10 in [10k,20k): half are below exactly 10k.
    assert stats.grouped_quantile([10, 10], [0, 10_000, 20_000], 0.5) == pytest.approx(10_000)
    assert stats.grouped_quantile([10, 30], [0, 10_000, 20_000], 0.5) == pytest.approx(10_000 + 10_000 / 3)


def test_only_one_zero_estimate_moe_is_counted():
    # Census rule: of several zero estimates, keep only the largest margin of error.
    assert stats.moe_sum([3, 12, 12], estimates=[5, 0, 0]) == pytest.approx(np.sqrt(9 + 144))


@pytest.mark.needs_raw
def test_blocks_fully_inside_keep_all_their_people():
    import blocks
    pieces = blocks.block_pieces()
    whole = pieces[pieces["piece_m2"] / pieces["block_m2"] > 0.999999]
    assert len(whole) > 500
    assert np.allclose(whole["Pop_Est"], whole["POP20"])


@pytest.mark.needs_raw
def test_block_race_table_adds_up():
    import blocks
    race = blocks.race_by_block()
    parts = race.drop(columns=["GEOID20", "total"]).sum(axis=1)
    assert (parts == race["total"]).all()


def test_interpolated_medians_reproduce_published_county_medians():
    """The bracket interpolation must land near the Census Bureau's own county medians."""
    import demographics
    check = demographics.median_check()
    assert (check["gap_pct"].abs() < 3).all(), check


@pytest.mark.needs_raw
def test_empty_mask_never_covers_a_block_with_residents():
    code = areal.WEST_TO_EAST[0]
    land, transform, crs, bg = dasymetric.plant_window(code)
    b = blocks.blocks_in(bg.to_crs("EPSG:4269").total_bounds)
    lived_in = dasymetric.rasterize([(g, 1) for g in b.loc[b["POP20"] > 0].to_crs(crs).geometry], out_shape=land.shape,
                                    transform=transform, fill=0, dtype="uint8").astype(bool)
    mask = dasymetric.empty_block_mask(code)
    assert mask.any() and not (mask & lived_in).any()


@pytest.mark.needs_raw
def test_the_reported_estimate_uses_the_empty_mask(monkeypatch):
    monkeypatch.setattr(areal, "WEST_TO_EAST", areal.WEST_TO_EAST[:1])

    def inside_one_mile():
        p = dasymetric.dasymetric_pieces()
        return p.loc[p["distance"] == 1, "Pop_Est"].sum()

    with_mask = inside_one_mile()
    monkeypatch.setattr(dasymetric, "empty_block_mask", lambda code: np.zeros(dasymetric.plant_window(code)[0].shape, bool))
    assert with_mask < inside_one_mile() / 2


def test_open_space_can_be_given_zero_weight():
    land = np.array([[21, 22, 23, 24]])
    got = dasymetric.allocate(land, np.ones_like(land), np.array([[1, 1, 3, 0]]), {1: 90}, classes=(22, 23, 24))
    assert got == pytest.approx({(1, 1): 30.0, (1, 3): 30.0})


@pytest.mark.needs_raw
def test_people_by_block_add_up_to_the_one_mile_estimate():
    by_block = dasymetric.one_mile_by_block()
    ring = dasymetric.dasymetric()
    ring = ring[ring["distance"] == 1].set_index("Plant_Code")["SUM_Pop_Est"]
    assert by_block.groupby("Plant_Code")["c_people"].sum().to_dict() == pytest.approx(ring.to_dict(), rel=0.005)


@pytest.mark.needs_raw
def test_plant_block_summary_counts_one_block_per_plant():
    t = dasymetric.plant_blocks()
    assert list(t["Plant_Code"]) == list(areal.WEST_TO_EAST)
    assert (t["block_pop_2020"] >= 0).all() and t["developed_pct_of_ring"].between(0, 100).all()


def test_open_space_share_is_measured_inside_and_outside_the_ring():
    land = np.array([[21, 22, 21, 21, 22, 11]])
    ring = np.array([[True, True, False, False, False, True]])
    assert dasymetric.open_space_share(land, ring, np.ones_like(ring)) == pytest.approx((50.0, 200 / 3))
