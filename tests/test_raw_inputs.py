"""Tests that read the large downloads are skipped, with the reason, on a clone that lacks them.
Faults caught: a fresh clone that errors instead of skipping, and a missing input going unnoticed
on a machine that is meant to have the data."""
import paths


def test_an_empty_folder_is_reported_as_missing_every_input(tmp_path):
    missing = paths.raw_inputs_missing(tmp_path)
    assert len(missing) == len(paths.RAW_INPUTS) == 12
    assert "reference/tl_2024_37_bg/tl_2024_37_bg.shp" in missing
    assert "data/raw/tl_2020_51_tabblock20.zip" in missing
    assert "data/raw/nlcd2025_6250.tif" in missing


def test_a_pattern_counts_as_present_when_one_file_matches(tmp_path):
    for rel in paths.RAW_INPUTS:
        f = tmp_path / rel.replace("*", "x")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("")
    assert paths.raw_inputs_missing(tmp_path) == []


def test_readme_names_every_raw_input_file():
    text = (paths.PROJECT / "README.md").read_text()
    for rel in paths.RAW_INPUTS:
        name = "ACSDT5Y2024.B01003" if "*" in rel else rel.split("/")[-1].replace(".shp", "")
        assert name in text, rel


def test_license_files_are_mit_for_code_and_cc_by_for_my_data():
    assert (paths.PROJECT / "LICENSE").read_text().startswith("MIT License")
    data = (paths.PROJECT / "LICENSE-data").read_text()
    assert "Attribution 4.0 International" in data and "third-party data, which keeps its own terms" in data


def test_readme_names_each_outside_data_source():
    lic = (paths.PROJECT / "README.md").read_text().split("## Data sources and licenses")[1]
    for needed in ("LICENSE", "LICENSE-data", "Census", "NLCD", "Microsoft US Building Footprints", "EIA-860", "keeps its own terms"):
        assert needed in lic, needed
