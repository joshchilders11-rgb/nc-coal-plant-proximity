"""This repository stands alone: the shared style and the reference tables are inside it.
Fault caught: a path that still points at a sibling folder of the old portfolio layout."""
import re

import paths


def test_reference_and_style_are_inside_the_repository():
    assert paths.REFERENCE == paths.PROJECT / "reference" and (paths.REFERENCE / "p2_bands.csv").exists()
    assert paths.STYLE == paths.PROJECT / "style" and (paths.STYLE / "palette.py").exists()


def test_no_source_file_or_readme_reaches_outside_the_repository():
    for f in [*paths.PROJECT.glob("src/*.py"), paths.PROJECT / "README.md"]:
        text = f.read_text()
        assert "PROJECT.parent" not in text, f.name
        assert not re.search(r"\]\(\.\./|src=\"\.\./|0[145]-[a-z-]+/", text), f.name
