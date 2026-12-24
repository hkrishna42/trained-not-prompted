"""Assignment rules (env_spec 1.1 section 16 item 23; P33, P34, P35-P38, P42; D-0114 to D-0116).

These rules run where a world is generated (T2.6), not in the daily loop. The interface, pinned by
T2.2's decision record, is storegym.assign: DEFAULTS, case_packs, shelf_lives, book_lead_times, each a
function of chain-wide inputs in SKU position order. mu_bar is P22, which env_spec 1.2 (D-0121)
defines as the item's mean daily sales per store over the train stores' listed item-store-days, not a
chain total; the tests feed it synthetic rates on that scale. The rule tests take their parameters from the
`params` argument, so they hold at any parameter values; only test_defaults_match_spec_1_1 and the
spec's own worked examples carry spec numbers, and they cite the version."""
import inspect
import math

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

CLASSES = ["short", "medium", "non_perishable"]


def _assign():
    return K.sg().assign


def test_defaults_match_spec_1_1():
    """15.3 in env_spec 1.1: P33 grid, P34 kappa 2.0, P35 3-7, P36 8-21, P38 1/1/1, P42 4 and 12."""
    assert _assign().DEFAULTS == {
        "case_pack_grid": [1, 2, 3, 4, 6, 8, 12, 16, 24],
        "kappa_pack": 2.0,
        "pack_min": {"perishable": 4, "non_perishable": 12},
        "shelf_days": {"short": [3, 7], "medium": [8, 21]},
        "lead_time": {"short": 1, "medium": 1, "non_perishable": 1},
    }


@st.composite
def _params(draw):
    grid = sorted(draw(st.sets(st.sampled_from([1, 2, 3, 4, 6, 8, 12, 16, 24, 36, 48]), min_size=1)))
    lo_s = draw(st.integers(2, 4))
    lo_m = draw(st.integers(6, 10))
    return {
        "case_pack_grid": grid,
        "kappa_pack": draw(st.floats(0.5, 14.0)),
        "pack_min": {"perishable": draw(st.sampled_from([1, 2, 3, 4, 6, 8, 12])),
                     "non_perishable": draw(st.sampled_from([1, 2, 3, 4, 6, 8, 12, 16, 24]))},
        "shelf_days": {"short": [lo_s, draw(st.integers(max(lo_s, 5), 10))],
                       "medium": [lo_m, draw(st.integers(max(lo_m, 14), 30))]},
        "lead_time": {"short": draw(st.integers(1, 2)), "medium": draw(st.integers(1, 4)),
                      "non_perishable": draw(st.integers(1, 7))},
    }


_items = st.integers(1, 50).flatmap(lambda n: st.tuples(
    st.lists(st.floats(0.0, 50.0), min_size=n, max_size=n),
    st.lists(st.sampled_from(CLASSES), min_size=n, max_size=n)))


@given(_items, st.one_of(st.just(None), _params()))
def test_case_pack_rule(items, params):
    """P34: pack_i = max(pack_min of the SKU's class, n_i), n_i the largest grid value at or below
    kappa_pack x mu_bar_i, or 1 if none is."""
    mu, cls = items
    p = params or _assign().DEFAULTS
    got = np.asarray(_assign().case_packs(mu, cls, p) if params else _assign().case_packs(mu, cls))
    for i, (m, c) in enumerate(zip(mu, cls, strict=True)):
        fits = [g for g in p["case_pack_grid"] if g <= p["kappa_pack"] * m]
        floor_ = p["pack_min"]["non_perishable" if c == "non_perishable" else "perishable"]
        assert got[i] == max(floor_, max(fits) if fits else 1), (i, m, c, got[i])


@pytest.mark.parametrize("mu,cls,pack", [
    (0.2, "non_perishable", 12), (0.2, "short", 4), (0.2, "medium", 4),  # item 23's example
    (1.5, "non_perishable", 12),                                          # P34: dry median
    (0.71, "short", 4), (1.04, "medium", 4), (2.18, "short", 4), (1.07, "medium", 4),  # fresh medians
    (5.0, "non_perishable", 12), (7.0, "short", 12), (13.0, "non_perishable", 24),
])
def test_case_pack_examples_at_the_defaults(mu, cls, pack):
    assert int(_assign().case_packs([mu], [cls])[0]) == pack


@given(_items, st.one_of(st.just(None), _params()))
def test_shelf_life_rule(items, params):
    """P37 (D-0115): within a perishable class, S_i = S_hi - floor(m (k_i - 1) / n_c), k_i the item's
    place in ascending mu_bar, ties by SKU position. Item 23: non-increasing in mu_bar, S_hi for the
    slowest item, inside the class's days. Non-perishables have shelf life 0 (section 10)."""
    mu, cls = items
    p = params or _assign().DEFAULTS
    got = np.asarray(_assign().shelf_lives(mu, cls, p) if params else _assign().shelf_lives(mu, cls))
    for c in ("short", "medium"):
        idx = [i for i, x in enumerate(cls) if x == c]
        if not idx:
            continue
        lo, hi = p["shelf_days"][c]
        m, n_c = hi - lo + 1, len(idx)
        order = sorted(idx, key=lambda i: (mu[i], i))
        for k, i in enumerate(order, start=1):
            assert got[i] == hi - math.floor(m * (k - 1) / n_c), (c, i, k)
            assert lo <= got[i] <= hi
        assert got[order[0]] == hi
        for a in idx:
            for b in idx:
                if mu[a] < mu[b]:
                    assert got[a] >= got[b], (a, b)
    assert all(got[i] == 0 for i, x in enumerate(cls) if x == "non_perishable")


def test_shelf_life_ties_go_by_sku_position():
    """Equal mu_bar: the earlier position ranks first, so it gets the longer life."""
    got = list(_assign().shelf_lives([1.0] * 5, ["short"] * 5))
    assert got == sorted(got, reverse=True) and got[0] == 7 and got[-1] >= 3


@given(_items)
def test_default_book_lead_time_is_one_day(items):
    """P38 in env_spec 1.1 (D-0116): every class defaults to 1 day."""
    _, cls = items
    assert np.all(np.asarray(_assign().book_lead_times(cls)) == 1)


@given(_items, _params())
def test_book_lead_time_follows_the_class(items, params):
    _, cls = items
    got = np.asarray(_assign().book_lead_times(cls, params))
    assert np.array_equal(got, [params["lead_time"][c] for c in cls])


def test_assignment_reads_only_chain_wide_inputs():
    """Item 23: every world gives each item the same pack_i and S_i. The rules take only chain-wide
    inputs (mu_bar from train data, P22; the class from a hash of item_id), no world, store or seed,
    and give the same answer on every call. That every generated world carries these values is
    T2.6's to test on its world configurations."""
    a = _assign()
    for fn in (a.case_packs, a.shelf_lives):
        assert list(inspect.signature(fn).parameters) == ["mu_bar", "shelf_class", "params"], fn
    assert list(inspect.signature(a.book_lead_times).parameters) == ["shelf_class", "params"]
    mu = [0.3, 2.0, 0.3, 7.5, 1.1, 0.05]
    cls = ["short", "medium", "short", "non_perishable", "medium", "short"]
    first = (list(a.case_packs(mu, cls)), list(a.shelf_lives(mu, cls)))
    a.case_packs([9.0], ["short"])
    a.shelf_lives([9.0, 0.1], ["medium", "medium"])
    assert (list(a.case_packs(mu, cls)), list(a.shelf_lives(mu, cls))) == first
