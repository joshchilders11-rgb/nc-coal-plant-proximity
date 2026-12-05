"""README top section: an 'In short' block with one image, three bullets and a link down,
its numbers generated from results/*.csv. Fault caught: a headline number typed by hand
that no longer matches the results."""
import pandas as pd

import paths
import readme_tables

C = pd.DataFrame({"Plant_Name": ["P", "P", "Q", "Q"], "Band": ["0-1 mi", "3-5 mi", "0-1 mi", "3-5 mi"],
                  "a_block_groups": [300.0, 900.0, 150.0, 700.0], "b_blocks": [200.0, 950.0, 50.0, 690.0],
                  "c_dasymetric": [180.0, 940.0, 250.0, 720.0],
                  "a_vs_b_pct": [50.0, -5.3, 200.0, 1.4], "c_vs_b_pct": [-10.0, -1.1, 400.0, 4.3]})
T = pd.DataFrame({"Plant_Name": ["P", "Q"], "a_block_groups": [1200.0, 850.0], "b_blocks": [1150.0, 740.0], "c_dasymetric": [1120.0, 970.0],
                  "b_vs_a_pct": [-4.2, -12.9], "c_vs_a_pct": [-6.7, 14.1]})


def test_in_short_numbers_come_from_the_result_tables():
    text = readme_tables.in_short(C, T)
    assert "740 to 1,150" in text          # 5-mile range by blocks
    assert "13%" in text                   # largest 5-mile gap between blocks and block groups
    assert "five times" in text and "50" in text and "250" in text   # Q inside 1 mile: 250 against 50


def test_in_short_has_one_image_three_bullets_and_a_link_down():
    text = readme_tables.in_short(C, T)
    assert text.count("![") == 1
    assert sum(1 for l in text.splitlines() if l.startswith("- **")) == 3
    assert "](#" in text


def test_readme_carries_the_generated_block_right_after_the_title():
    readme = (paths.PROJECT / "README.md").read_text()
    assert readme.index("## In short") < readme.index("## Data")
    assert "<!-- inshort:start -->" in readme and "<!-- inshort:end -->" in readme


def test_one_line_result_is_one_sentence_with_numbers_from_the_tables():
    s = readme_tables.one_line(C, T)
    assert "740 to 1,150" in s and "13%" in s and "five times" in s
    assert s.count(". ") == 0 and s.endswith(".")
