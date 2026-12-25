"""The dispersion check of class H*'s case rule (D-0261's condition, prof-or T3.1 r2 M2)."""
import dispersion_t31 as D
import numpy as np
import pytest
import simkit as K
from scipy.stats import nbinom, poisson

from experiments.arms.heuristic import expected_sales


def world(rate, *, k=2.0, pi=0.0, life=5, pack=4, **store):
    n = len(rate)
    return K.make_world(n=n, t=14, w=8, h=8, sku={
        "shelf_life": [life] * n, "case_pack": [pack] * n, "list_price": [4.0] * n, "unit_cost": [2.6] * n,
        "price_range": [[2, 6]] * n, "dispersion": [k] * n, "zero_share": [pi] * n, "lead_time": [1] * n,
        "log_base": np.log(np.tile(np.asarray(rate) / (1 - pi), (22, 1))).tolist()}, **store)


def test_a_case_sells_what_the_sum_of_its_days_says():
    # 3 days of negative binomial demand, size 0.5 and mean 1: two units sell 1 - P(0) + 1 - P(0 or 1) on average
    total = nbinom(1.5, 0.5 / 1.5)
    assert D.sold(2, 3, 1.0, 0.5, 0.0) == pytest.approx(2 - 2 * total.pmf(0) - total.pmf(1))
    # with zero inflation, by listing the days that are not forced to 0
    by_hand = sum(p * sum(1 - nbinom(0.5 * m, 1 / 3).cdf(j) for j in range(2)) for m, p in ((1, 0.375), (2, 0.375), (3, 0.125)))
    assert D.sold(2, 3, 1.0, 0.5, 0.5) == pytest.approx(by_hand)


def test_a_huge_size_is_the_arms_own_poisson_count():
    for n, life, mean in ((4, 5, 0.6), (12, 3, 5.0)):
        assert D.sold(n, life, mean, 1e7, 0.0) == pytest.approx(expected_sales(n, life * mean), rel=1e-5)
        assert D.sold(n, life, mean, 1e7, 0.0) == pytest.approx(poisson.sf(range(n), life * mean).sum(), rel=1e-5)


def test_only_skus_between_the_two_break_evens_are_counted():
    # life 5, case of 4, size 0.5: Poisson breaks even at x = 0.564 and the true count at 0.86 (R-20261225-022832-8a8e30)
    x = np.array([0.50, 0.60, 0.84, 0.88, 2.0])
    got = D.gap(world(x * 4 / 5, k=0.5))
    assert got["in_gap"].tolist() == [False, True, True, False, False]
    assert (got["loss_a_case"][got["in_gap"]] < 0).all()
    assert not D.gap(world(x * 4 / 5, k=1e6))["in_gap"].any()


def test_zero_inflation_is_read_and_non_perishables_are_left_out():
    assert D.gap(world([0.6], k=5.0, pi=0.7))["in_gap"].tolist() == [True]
    assert D.gap(world([0.6], k=5.0))["in_gap"].tolist() == [False]
    assert D.gap(world([0.5], k=0.5, life=0))["in_gap"].tolist() == [False]


def test_a_sealed_world_is_refused():
    with pytest.raises(PermissionError):
        D.gap({**world([0.5]), "family": "test"})


def test_the_sold_out_reading_is_the_arithmetic_runs_and_falls_with_the_size():
    # R-20261225-022832-8a8e30: at 3 a day and size 2, 6 units sell out on 16% of days and the estimate settles at 0.93
    assert D.long_run(3.0, 6, 2.0, 0.0) == pytest.approx(0.926, abs=0.001)
    assert D.stock(3.0, 2.0, 0.0) == 6
    low = [D.gap(world([3.0], k=k))["reading"][0] for k in (0.25, 0.5, 2.0, 1e6)]
    assert low == sorted(low)
    assert low[-1] == pytest.approx(1, abs=1e-3)
    assert D.gap(world([3.0], k=2.0, pi=0.3))["reading"][0] < low[2]
    assert np.isnan(D.gap(world([0.5]))["reading"][0])            # under 1 a day the shelf is one or two units: not read


def test_either_limit_asks_for_the_count_to_be_revisited():
    near, far = 0.6 * 4 / 5, 3.0
    assert D.summary([world([far] * 20, k=2.0)])["revisit_the_count"] is False
    assert D.summary([world([near] * 2 + [far] * 18, k=2.0)])["revisit_the_count"] is False     # 10% is not above 10%
    assert D.summary([world([near] * 3 + [far] * 17, k=2.0)])["revisit_the_count"] is True
    assert D.summary([world([far] * 20, k=0.5)])["revisit_the_count"] is True                   # by the reading alone
    mixed = D.summary([world([far] * 12, k=2.0), world([far] * 8, k=0.5)])
    assert mixed["revisit_the_count"] is False                                                  # the median hides the 8
    assert mixed["short"]["share_of_those_reading_below_the_limit"] == pytest.approx(0.4)       # so their share is reported
