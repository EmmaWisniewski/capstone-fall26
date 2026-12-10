import re
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "tests" / "samples"


@pytest.fixture
def root() -> Path:
    return ROOT


@pytest.fixture
def samples_dir() -> Path:
    return SAMPLES


@pytest.fixture(scope="module")
def practice_root(tmp_path_factory) -> Path:
    """A copy of config/ and review/ with the practice law list (tests/samples/
    law_list_2021_2025.csv) and the 2021–2025 window, for tests whose answers depend on the years.
    Next year's analyst widens the real window and decides the new year's laws (runbook steps 1–2);
    these tests must still pass. Copy it before changing anything in it: it's shared by a module."""
    practice = tmp_path_factory.mktemp("practice")
    for d in ("config", "review"):
        shutil.copytree(ROOT / d, practice / d)
    shutil.copy(SAMPLES / "law_list_2021_2025.csv", practice / "config" / "law_list.csv")
    path = practice / "config" / "settings.toml"
    text = path.read_text("utf-8")
    text = re.sub(r"(?m)^approved_from = .*$", 'approved_from = "2021-01-01"', text)
    text = re.sub(r"(?m)^approved_to = .*$", 'approved_to = "2025-12-31"', text)
    text = re.sub(r"(?m)^(discover_years|cthru_fiscal_years) =", r"# \1 =", text)
    path.write_text(text, "utf-8")
    return practice
