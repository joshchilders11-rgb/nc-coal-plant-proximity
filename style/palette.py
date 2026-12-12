"""Figure colors. The same file is used in the sister repository nc-datacenter-construction-detection,
so the "Project 04" entries below are unused here and kept only so the two copies stay identical.

HOW TO CHANGE THE LOOK
  Colors:  edit the hex values in this file. Each name is used by role, so changing
           RESULT["detected"] recolors that result on the map, the validation figure
           and the interactive map at once.
  Fonts and sizes:  edit style/portfolio.mplstyle (the "font.sans-serif" and
           "font.size" lines).
Then rerun the figure scripts (`python src/run.py`).

The hues are the Okabe-Ito set, chosen to stay apart for readers with color-vision
deficiency. RESULT's three hues were checked on all pairs with the dataviz palette
validator on 2026-12-05 (worst pair 11.4 under simulated protanopia; target 8 or more).
The amber is light against white (2.25 to 1), so it is always drawn with a dark edge.
"""
from pathlib import Path

STYLE_SHEET = str(Path(__file__).resolve().parent / "portfolio.mplstyle")

# Neutrals (the first three are repeated in portfolio.mplstyle)
INK = "#1a1a1a"        # text, outlines
MUTED = "#5f6368"      # captions, tick labels
GRID = "#e3e3e0"       # grid lines
RULE = "#b5b5b0"       # frames, light outlines
SURFACE = "#ffffff"
LAND = "#f1f0ea"       # map land, quiet fill
LAND_FAINT = "#f7f7f4"  # land outside the area of interest
BAND = "#c9c9c5"       # range bars, accept windows
ZERO = "#999999"       # zero lines

# Okabe-Ito hues
GREEN, BLUE, AMBER, VERMILION, PINK, SKY, YELLOW = "#009E73", "#0072B2", "#E69F00", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442"
GRAY = "#8a8a86"

# Project 04: one color per result, everywhere
RESULT = {"detected": GREEN, "not detected": BLUE, "uncertain": AMBER, "not analyzed": GRAY}

# Project 04: validation outcomes and interactive-map categories
OUTCOME = {"detected": GREEN, "missed": VERMILION, "uncertain": AMBER, "false alarm": PINK, "correct no": SKY,
           "break found, unvalidated": BLUE, "no break": SKY, "not scored": GRAY, "calibration half (not scored)": YELLOW}

# Project 04: time-series lines
SERIES = {"ndvi": GREEN, "bsi": VERMILION, "vh": BLUE, "event": PINK, "break": INK}

# Project 04: aerial photo chips
CHIP_OUTLINE, CHIP_OUTLINE_EDGE, CHIP_BAR = "#FFD700", "#000000", "#ffffff"

# Project 01: one color per method
METHOD = {"a_block_groups": BLUE, "b_blocks": VERMILION, "c_dasymetric": GREEN}

# Project 01: population density, light to dark (one hue)
DENSITY_RAMP = ["#fdebd9", "#fbc48c", "#f1934e", "#cf5f1b", "#8a3a0c"]

# Project 01: land-cover classes on the method (c) panel
LANDCOVER = {"other": LAND, "developed": "#b5485d", "water": "#8fb8d8", "outside": SURFACE, "developed_empty": "#7d7d78"}


def use():
    """Apply the shared style sheet. Call once, right after importing pyplot."""
    import matplotlib.pyplot as plt
    plt.style.use(STYLE_SHEET)
