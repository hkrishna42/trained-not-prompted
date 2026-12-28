"""D-0536's figure on two constructed worlds of two SKUs, worked out by hand."""
from types import SimpleNamespace

import numpy as np
import pytest

from analysis import static_gain as s
from storegym.world import GRID


def world(level):
    """List price 100, allowed 0.90 to 1.10. SKU 0: cost 50, elasticity -2, best at list, 50 a unit of demand. SKU 1: cost
    70, elasticity -6: 30 at list and 20 x 0.9^-6 = 37.6335 at 0.90, the best allowed. 0.80 would give 38.147."""
    book = SimpleNamespace(W=0, p_ref=np.full(2, 100.0), cents=np.tile(np.round(np.array(GRID) * 10000), (2, 1)),
                           lo=np.full(2, 4), hi=np.full(2, 6))
    true = SimpleNamespace(c=np.array([50.0, 70.0]), beta=np.array([-2.0, -6.0]), pi=np.zeros(2), lambda_max=8.0,
                           log_mean=np.log([level]))
    return SimpleNamespace(book=book, true=true)


ONE, TWO = 7.6335 / 530, 76.335 / 350  # demand (10, 1) and (1, 10)


def test_the_gain_is_weighted_by_money_and_a_price_outside_the_range_never_counts():
    assert s.store_gain(world([10.0, 1.0])) == pytest.approx(ONE, rel=1e-4)
    assert s.store_gain(world([1.0, 10.0])) == pytest.approx(TWO, rel=1e-4)


def test_the_figures_over_the_worlds():
    got = s.figures([world([10.0, 1.0]), world([1.0, 10.0])])
    mid = round(50 * (ONE + TWO), 2)
    assert got == {"worlds": 2, "mean": mid, "median": mid, "smallest": 1.44, "largest": 21.81}


def test_without_a_registered_run_it_refuses(monkeypatch, tmp_path):
    monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)
    with pytest.raises(SystemExit):
        s.main([str(tmp_path), str(tmp_path)])
