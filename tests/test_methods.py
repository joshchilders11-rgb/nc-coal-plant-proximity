"""Small checks on the other two methods and on the margin-of-error arithmetic."""
import numpy as np
import pytest

import stats
import dasymetric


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


def test_blocks_fully_inside_keep_all_their_people():
    import blocks
    pieces = blocks.block_pieces()
    whole = pieces[pieces["piece_m2"] / pieces["block_m2"] > 0.999999]
    assert len(whole) > 500
    assert np.allclose(whole["Pop_Est"], whole["POP20"])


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
