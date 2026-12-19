import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))

import pytest
from make_sample_images import main as make_samples


@pytest.fixture()
def sample_gallery(tmp_path):
    folder = tmp_path / "gallery"
    make_samples(str(folder))
    return folder
