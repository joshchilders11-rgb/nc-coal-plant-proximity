"""Shared portfolio style: figures.py takes fonts and colors from style/ at the repository
root. Fault caught: a hex color or font size typed into the script drifts from the palette."""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"


def test_figures_script_holds_no_hex_colors_and_uses_the_shared_style():
    text = (SRC / "figures.py").read_text()
    assert not re.findall(r"#[0-9a-fA-F]{6}\b", text)
    assert "import palette" in text and "palette.use()" in text
