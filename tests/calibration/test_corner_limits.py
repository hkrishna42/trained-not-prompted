"""D-0534's calculation against env_spec 5.2's table, on constructed input only."""
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.stats import norm

from analysis import corner_limits as c
from storegym.world import GRID

# env_spec 5.2, "What it gives": b_hat, then (best grid price, gain over list in per cent) at r = 0.693, 0.833, 1, 1.2, 1.442
R = (np.exp(-c.A), 0.833, 1.0, 1.2, np.exp(c.A))
TABLE = {0.45: [(1.2, 9.1), (1.2, 3.1), (1.0, 0), (0.9, 3.0), (0.8, 13.6)],
         0.40: [(1.2, 9.4), (1.2, 2.6), (1.0, 0), (0.9, 2.9), (0.8, 11.8)],
         0.30: [(1.2, 9.4), (1.1, 2.3), (1.0, 0), (0.9, 1.6), (0.9, 10.6)],
         0.25: [(1.2, 8.6), (1.1, 1.9), (1.0, 0), (1.0, 0), (0.9, 10.2)],
         0.20: [(1.1, 7.8), (1.1, 0.9), (1.0, 0), (1.0, 0), (0.9, 6.9)],
         0.15: [(1.1, 7.3), (1.0, 0), (1.0, 0), (1.0, 0), (1.0, 0)]}


def book(g, lo=0, hi=7):
    """One SKU per margin in g, list price 100."""
    n = len(g)
    return SimpleNamespace(p_ref=np.full(n, 100.0), cents=np.tile(np.round(np.array(GRID) * 10000), (n, 1)), c=100 * (1 - np.array(g)),
                           lo=np.full(n, lo), hi=np.full(n, hi), lambda_max=8.0)


@pytest.mark.parametrize("g", TABLE)
def test_the_table_of_5_2(g):
    best, gain = c.optimum(-np.array(R) / g, book([g]), 0, 0, len(GRID) - 1)
    assert [GRID[j] for j in best] == [price for price, _ in TABLE[g]]
    assert 100 * gain == pytest.approx([x for _, x in TABLE[g]], abs=0.06)


G, S = [0.45, 0.30, 0.15], np.array([0.2, 0.3, 0.45])
B = 1 / np.array(G)


def test_with_the_narrow_range_every_other_best_price_than_list_is_a_corner():
    narrow = book(G, 4, 6)
    for i, g in enumerate(G):
        best, _ = c.optimum(c.draws(1 / g, S[i], c.A), narrow, i, 4, 6)
        assert set(best) <= {4, 5, 6}
    other = np.mean([(c.optimum(c.draws(b, s, c.A), narrow, i, 4, 6)[0] != 5).mean() for i, (b, s) in enumerate(zip(B, S, strict=True))])
    assert other > 0 and c.corner_share(B, S, narrow, 1) == pytest.approx(other)


def test_no_corner_at_a_limit_near_0_and_the_widest_limit_is_the_last_that_holds():
    narrow = book(G, 4, 6)
    assert c.corner_share(B, S, narrow, 1e-6) == 0
    f = c.widest_factor(B, S, narrow)
    assert c.corner_share(B, S, narrow, f) <= 0.10 < c.corner_share(B, S, narrow, f + 0.001)


def test_the_truncated_mass():
    got = c.at_limit(B, S, book(G, 4, 6), c.A)["mass"]
    assert got == pytest.approx(np.mean(1 - (norm.cdf(c.A / S) - norm.cdf(-c.A / S))))


def test_the_draws_stay_inside_the_limit_and_are_symmetric():
    ln_r = np.log(-c.draws(3.0, 0.4, c.A) / 3.0)
    assert np.all(np.abs(ln_r) < c.A) and ln_r == pytest.approx(-ln_r[::-1])


def test_check_gives_the_figures_of_d_0534_and_refuses_few_skus_or_another_range():
    g = [0.45, 0.40, 0.30, 0.25, 0.20]
    b = book(g, 4, 6)
    table = {"fitted": {"skus": [{"source": "data", "b_hat": 1 / x, "s": 0.3} for x in g]}}
    world = SimpleNamespace(raw={"family": "dev", "shift": None, "variants": None}, book=b,
                            true=SimpleNamespace(draw_r=np.ones(5), beta=-1 / np.array(g), source=["data"] * 5, c=b.c, lambda_max=8.0))
    out = c.check(table, world)
    assert [x["factor_of_ln3_over_3"] for x in out["by_limit"]] == list(c.FACTORS) and out["items"] == 5
    assert set(out["whole_grid_at_the_present_limit"]) == {"outside_0.90_to_1.10", "at_an_end_of_the_grid"}
    with pytest.raises(ValueError, match="fewer than five"):
        c.check({"fitted": {"skus": table["fitted"]["skus"][:4]}}, world)
    b.hi = np.full(5, 7)
    with pytest.raises(ValueError, match="range"):
        c.check(table, world)


def test_without_a_registered_run_it_refuses(monkeypatch, tmp_path):
    monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)
    with pytest.raises(SystemExit):
        c.main([str(tmp_path), str(tmp_path / "w.json")])
