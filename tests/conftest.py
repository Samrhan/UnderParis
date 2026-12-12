from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "data" / "canonical"


@pytest.fixture(scope="session")
def root():
    return ROOT


def need(path: Path):
    """An acceptance test fails (and is not skipped) if its input is missing."""
    assert path.exists(), f"missing input: {path.relative_to(ROOT)}"
    return path
