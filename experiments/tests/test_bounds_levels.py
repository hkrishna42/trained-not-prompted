"""T3.3: bounds_check plays the levels of lead_time, grid and naive_all in several processes (--workers);
the rows and metrics must be the serial ones, and each level is written to the run folder as it ends."""
import json

import pytest
import simkit as K

from experiments import bounds_check as B


def small_world(regime="free", shift=None):
    """A small world with perishables and lead times (top level, so a spawned process can import it)."""
    w = K.make_world(n=3, t=20, w=14, h=14, q_max=64, pricing_regime=regime,
                     sku={"shelf_life": [3, 0, 5], "lead_time": [1, 2, 3]})
    return K.with_shift(w, *shift) if shift else w


def strip(x):
    """x without machine time."""
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if "cpu" not in k}
    if isinstance(x, list | tuple):
        return [strip(v) for v in x]
    return x


@pytest.mark.parametrize("section", ["lead_time", "grid", "naive_all"])
def test_parallel_levels_give_the_serial_rows_and_are_kept_as_they_end(section, tmp_path, monkeypatch):
    fn = getattr(B, f"sec_{section}")
    runs = {}
    for workers in (1, 2):
        monkeypatch.setattr(B, "WORKERS", workers)
        monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path / f"w{workers}"))
        (tmp_path / f"w{workers}").mkdir()
        out = []
        runs[workers] = (strip(fn(out, levels=(0, 2), world_fn=small_world)), strip(out))
        for d in (0, 2):
            assert json.loads((tmp_path / f"w{workers}" / "levels" / f"{section}_d_L_{d}.json").read_text())
    assert json.dumps(runs[1], sort_keys=True, default=float) == json.dumps(runs[2], sort_keys=True, default=float)


def test_lead_time_runs_on_a_level_list_without_nominal(monkeypatch):
    """A run of one level (to size its memory) takes that level as its price base; its level is the same
    as in a run that has nominal first, apart from the ratio to nominal."""
    monkeypatch.setattr(B, "WORKERS", 1)
    monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)
    one = strip(B.sec_lead_time([], levels=(2,), world_fn=small_world))["lead_time"]["d_L_plus_2"]
    two = strip(B.sec_lead_time([], levels=(0, 2), world_fn=small_world))["lead_time"]["d_L_plus_2"]
    for m in (one, two):
        m.pop("mean_price_multiplier_vs_nominal")
    assert json.dumps(one, sort_keys=True, default=float) == json.dumps(two, sort_keys=True, default=float)
