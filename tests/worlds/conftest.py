"""T2.6c: the tests of the world generator, scripts/worlds.py. They write simulated inputs into pytest's temporary folder
and read what the generator makes of them. The repository's root goes on sys.path because scripts/ and analysis/ run from
it; tests/sim has the simulator's kit, tests/calibration the calibration's."""
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "sim"), str(ROOT / "tests" / "calibration")]


@pytest.fixture(autouse=True)
def outside_a_run(monkeypatch):
    """The generator and storegym ask which registered run they are in. Each test starts outside of one, also when the
    tests themselves run under ./h run exec, and sets what it needs. So no test writes into the real run's folder."""
    import storegym.world
    for name in [k for k in os.environ if k.startswith("HARNESS_")]:
        monkeypatch.delenv(name)
    monkeypatch.setattr(storegym.world, "_RUN_KIND", None)
    monkeypatch.setattr(storegym.world, "_DECLARED", None)


@pytest.fixture(scope="session")
def full(tmp_path_factory):
    import worldkit
    return worldkit.Run(tmp_path_factory.mktemp("full"), worldkit.FULL, kind="smoke")  # so that it leaves a result.json


@pytest.fixture(scope="session")
def tiny_in_a_run(tmp_path_factory):
    import worldkit
    return worldkit.Run(tmp_path_factory.mktemp("tiny in a run"), worldkit.TINY, kind="smoke")


@pytest.fixture(scope="session")
def tiny(tmp_path_factory):
    import worldkit
    return worldkit.Run(tmp_path_factory.mktemp("tiny"), worldkit.TINY)
