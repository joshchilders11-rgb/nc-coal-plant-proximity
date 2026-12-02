"""Checks on the building-footprint test of where method (c) puts people."""
import numpy as np
import pytest
from rasterio.transform import from_origin
from shapely.geometry import box

import buildings

GRID = from_origin(0, 90, 30, 30)   # 3 x 3 cells of 30 m, top-left at (0, 90)


def test_each_cell_gets_the_largest_footprint_touching_it():
    big = box(1, 61, 59, 89)        # spans the two top-left cells, about 1,624 m2
    small = box(40, 70, 50, 80)     # inside the second of those cells, 100 m2
    lone = box(62, 2, 72, 12)       # bottom-right cell, 100 m2, clear of the cell centre
    got = buildings.largest_footprint((3, 3), GRID, [big, small, lone])   # unsorted, small would win
    assert got[0, 0] == pytest.approx(big.area)
    assert got[0, 1] == pytest.approx(big.area)
    assert got[2, 2] == pytest.approx(100)
    assert got[1, 1] == 0 and got[0, 2] == 0


def test_people_are_summed_by_footprint_band():
    people = np.array([[10.0, 5.0, 2.0, 1.0, 7.0]])
    largest = np.array([[0.0, 0.5, 500.0, 5000.0, 150.0]])
    keep = np.array([[True, True, True, True, False]])
    got = buildings.people_by_band(people, largest, keep, edges=(0, 500, np.inf))
    assert got == pytest.approx({"no footprint": 10.0, "under 500 m2": 5.0, "500 m2 or more": 3.0})
