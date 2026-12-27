"""T3.3's report script (experiments/t33_report.py): its arithmetic on rows small enough to work by hand."""
import math

import pytest

from experiments import t33_report as T


def row(sku, method, jo, jn, bound=0.0):
    return {"sku": sku, "method": method, "J_oracle": jo, "J_naive": jn, "bound": bound}


def test_shares_by_kind_are_b24s_three_figures():
    """Two pairs. Pair 1: D = 10 + 30 = 40 (exact 10, age-aware 30). Pair 2: D = 20 + 40 + 40 = 100
    (exact 20, base-stock 40, age-aware 40). Pooled gap 140; age-aware 70 of it on 2 of 5 SKU-pairs."""
    p1 = [row(0, "exact", 15, 5), row(1, "age-aware-z+1-g0", 40, 10)]
    p2 = [row(0, "exact", 25, 5), row(1, "base-stock-3", 50, 10), row(2, "age-aware-z+2-g2", 60, 20)]
    sh, left = T.kind_shares([p1, p2])
    assert left == []
    a = sh["age-aware"]
    assert a["skus"] == 2 and a["share_of_skus"] == pytest.approx(2 / 5)
    assert a["share_of_gap"] == pytest.approx(70 / 140)
    assert a["mean_pair_share"] == pytest.approx((30 / 40 + 40 / 100) / 2)
    rules = sh["rules (age-aware + base-stock)"]
    assert rules["skus"] == 3 and rules["share_of_gap"] == pytest.approx(110 / 140)
    assert sh["age-aware with markdown step 0"]["skus"] == 1
    assert sum(sh[k]["share_of_gap"] for k in ("exact", "base-stock", "age-aware")) == pytest.approx(1)


def test_a_pair_without_a_positive_gap_is_left_out_and_listed():
    sh, left = T.kind_shares([[row(0, "exact", 5, 10)], [row(0, "exact", 10, 5)]])
    assert left == [0] and sh["exact"]["share_of_gap"] == pytest.approx(1)


def test_the_ceiling_is_bound_minus_oracle_over_the_set_over_D():
    rows = [row(0, "exact", 10, 0, bound=12), row(1, "restricted", 20, 5, bound=30), row(2, "age-aware-z+0-g1", 5, 1, bound=9)]
    assert T.ceiling(rows, {1, 2}, 50.0) == pytest.approx((10 + 4) / 50)
    assert T.gap(rows) == 29


def test_mean_and_standard_error():
    m, se = T.mean_se([1.0, 3.0, 5.0, 7.0])
    assert m == 4 and se == pytest.approx(math.sqrt(20 / 3) / 2)


def test_the_kind_of_a_method():
    assert [T.family(x) for x in ("age-aware-z-2-g1", "age-blind-10", "base-stock-2", "exact", "restricted")] == \
        ["age-aware", "age-blind", "base-stock", "exact", "restricted"]
