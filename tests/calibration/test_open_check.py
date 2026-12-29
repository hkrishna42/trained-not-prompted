"""D-0535's open record, on constructed input worked out on docs/review_responses/T2.6e-record-and-report.md."""
import pytest

from analysis import open_check as o
from analysis.calibration import fit
from storegym.assign import CLASSES

SKUS = [{"beta_tilde": float(-i), "shelf_class": CLASSES[i % 3]} for i in range(1, 51)]
BY_CLASS = {c: {**fit.summary(v), "wrong_sign": 0} for k, c in enumerate(CLASSES) for v in [[float(-i) for i in range(1, 51) if i % 3 == k]]}


def closed():
    return {"beta_tilde": {"by_class": {c: {k: float(v) for k, v in t.items()} for c, t in BY_CLASS.items()}},
            "truncated_mass": {"items": 11, "mean": 0.01, "smallest": 0.001, "largest": 0.05}, "corners": {"data": {"items": 11}}, "metrics": {"worlds": 42}}


def test_the_estimates_stand_over_all_and_every_other_field_is_copied():
    was, got = closed(), o.open_record(closed(), {"fitted": {"skus": SKUS}})
    assert got["beta_tilde"] == pytest.approx({"items": 50, "p10": -45.1, "p25": -37.75, "median": -25.5, "p75": -13.25, "p90": -5.9, "wrong_sign": 0})
    assert got["truncated_mass"] == {"items": 11, "mean": 0.01}
    assert {k: v for k, v in got.items() if k not in ("beta_tilde", "truncated_mass")} == {k: v for k, v in was.items() if k not in ("beta_tilde", "truncated_mass")}


def test_it_stops_on_estimates_that_the_check_did_not_read():
    with pytest.raises(ValueError, match="not those"):
        o.open_record(closed(), {"fitted": {"skus": [{**SKUS[0], "beta_tilde": 1.0}, *SKUS[1:]]}})


def test_without_a_registered_run_it_refuses(monkeypatch, tmp_path):
    monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)
    with pytest.raises(SystemExit):
        o.main([str(tmp_path), str(tmp_path)])
