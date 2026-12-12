import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

import paths  # noqa: E402


def pytest_configure(config):
    config.addinivalue_line("markers", "needs_raw: reads the large downloads that are not in the repository")


def pytest_collection_modifyitems(config, items):
    missing = paths.raw_inputs_missing()
    if not missing:
        return
    skip = pytest.mark.skip(reason=f"needs raw data that is not in the repository ({len(missing)} inputs missing, first: {missing[0]}); see How to reproduce in the README")
    for item in items:
        if "needs_raw" in item.keywords:
            item.add_marker(skip)
