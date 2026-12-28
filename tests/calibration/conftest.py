"""T2.4a: the tests of analysis/calibration. They read simulated files only, which they write themselves in
pytest's temporary folder (or, for test_cal_pipeline.py, which the generator writes there). The repository
root goes on sys.path because analysis/ runs from it (python -m analysis.calibration.<module>)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def done(tmp_path_factory):
    import runkit
    return runkit.Done(tmp_path_factory.mktemp("run"))


@pytest.fixture(scope="session")
def few(tmp_path_factory):
    """A run on departments of five, four and one chosen items. The dispersions' floor is put where one of the 20 item-stores
    of the train-and-dev stores lies below it, which asks Hari nothing, and two of the test stores' 20, which would."""
    import runkit

    from analysis.calibration import fit
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(fit, "K_MIN", runkit.FLOOR)
        return runkit.Done(tmp_path_factory.mktemp("few"), runkit.FEW)
