"""T3.3c: hindsight's exact route (refmip._exact) holds only its layers, stored compactly, and one piece of
successor rows, for memory only. Every output must be exactly, with ==, that of the route T3.3 passed
(experiments/refmip_t33.py, refmip.py at abf64e4), and the switch to the programme must come at the
same work."""
import dataclasses
import itertools
import tracemalloc

import numpy as np
import pytest
import simkit as K

from experiments import refdp, refmip, refmip_t33, refmodel

KEYS = ("bound", "dual", "incumbent", "method", "status", "message", "prices", "orders")


def case(lead, shelf, regime="free", zero_days=False, t=18, cap_days=5, seed=1):
    world = K.make_world(n=1, t=t, w=10, h=10, q_max=64, d_cap=cap_days, pricing_regime=regime,
                         start_date="2013-03-01",
                         sku={"shelf_life": [shelf], "lead_time": [lead], "case_pack": [2], "price_range": [[3, 6]],
                              "log_base": [[1.0]] * (t + 10)})
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv)[:, 0, :].astype(np.int64)
    if zero_days:                                   # no demand every other day: many actions tie in value
        D[::2] = 0
    return refmodel.skus(obs, priv, q_max=world["q_max"])[0], D


CASES = [(1, 3, "free", False), (3, 3, "free", False), (2, 0, "constrained", False), (1, 3, "free", True),
         (3, 2, "constrained", True), (4, 2, "free", False), (2, 4, "constrained", False), (1, 0, "free", True)]


def lean(monkeypatch, sku, D, piece, dp_work=refmip.DP_WORK):
    monkeypatch.setattr(refmip, "PIECE_ROWS", piece)
    out = refmip._exact(sku, D, dp_work)
    return {k: out[k] for k in KEYS}


def t33(sku, D, dp_work=refmip.DP_WORK):
    out = refmip_t33._exact(sku, D, dp_work)
    return {k: out[k] for k in KEYS}


@pytest.mark.parametrize("lead,shelf,regime,zero_days", CASES)
def test_the_lean_route_gives_exactly_the_output_t33_passed(monkeypatch, lead, shelf, regime, zero_days):
    sku, D = case(lead, shelf, regime, zero_days)
    assert sku.hold == (regime == "constrained" and shelf == 0)
    ref = t33(sku, D)
    for piece in (61, 10**12) if lead > 2 else (1, 7, 61, 10**12):     # tiny pieces only where states are few
        assert lean(monkeypatch, sku, D, piece) == ref, piece


@pytest.mark.parametrize("lead,shelf", [(3, 3), (4, 2), (2, 0)])
def test_the_switch_to_the_programme_comes_at_the_same_work(monkeypatch, lead, shelf):
    """The smallest dp_work at which T3.3's route completes is the lean route's too: one unit below it,
    both raise TooBig with the same count, and bound() goes on to route 3 in both."""
    sku, D = case(lead, shelf)
    lo, hi = 1, refmip.DP_WORK
    while lo < hi:
        mid = (lo + hi) // 2
        try:
            refmip_t33._exact(sku, D, mid)
            hi = mid
        except refdp.TooBig:
            lo = mid + 1
    with pytest.raises(refdp.TooBig) as old:
        refmip_t33._exact(sku, D, lo - 1)
    for piece in (29, 10**12):
        assert lean(monkeypatch, sku, D, piece, dp_work=lo) == t33(sku, D, dp_work=lo)
        with pytest.raises(refdp.TooBig) as new:
            lean(monkeypatch, sku, D, piece, dp_work=lo - 1)
        assert new.value.args == old.value.args


def test_bound_is_unchanged_on_every_route(monkeypatch):
    """bound() with the lean route against bound() with T3.3's, SKU by SKU, on a world whose SKUs take
    route 1, route 2 and, with a small dp_work, route 3."""
    world = K.make_world(n=4, t=16, w=10, h=10, q_max=64, d_cap=5, start_date="2013-03-01",
                         sku={"shelf_life": [0, 3, 2, 4], "lead_time": [1, 2, 3, 1], "case_pack": [2, 2, 3, 2],
                              "price_range": [[3, 6]] * 4, "log_base": [[1.0] * 4] * 26})
    env = K.env_for(world)
    obs, _ = env.reset(seed=3)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv)
    skus = refmodel.skus(obs, priv, q_max=world["q_max"])
    monkeypatch.setattr(refmip, "PIECE_ROWS", 11)
    for dp_work in (refmip.DP_WORK, 2_000):
        new = [refmip.bound(s, D[:, i, :], dp_work=dp_work) for i, s in enumerate(skus)]
        with monkeypatch.context() as m:
            m.setattr(refmip, "_exact", refmip_t33._exact)
            old = [refmip.bound(s, D[:, i, :], dp_work=dp_work) for i, s in enumerate(skus)]
        assert [{k: b[k] for k in KEYS} for b in new] == [{k: b[k] for k in KEYS} for b in old]
        assert {b["method"] for b in new} >= ({"dp"} if dp_work == refmip.DP_WORK else {"dp", "mip"})


def test_the_pieces_cover_every_state_once_and_respect_the_size(monkeypatch):
    sku, _ = case(3, 3)
    X = np.array(refdp.enumerate_states(sku, sku.cap, sku.cap, None))[:200]
    n = len(sku.allowed) * (refdp._qmax(sku, X, sku.cap) + 1)
    for size in (1, 50, 10**9):
        monkeypatch.setattr(refmip, "PIECE_ROWS", size)
        p = refmip._pieces(sku, 0, X)
        assert p[0][0] == 0 and p[-1][1] == len(X) and all(b == c for (_, b), (c, _) in itertools.pairwise(p))
        assert all(n[a:b].sum() <= size + n.max() for a, b in p)


def test_the_lean_route_holds_less_than_t33s(monkeypatch):
    """The point of the change, on one larger case: the traced peak (numpy reports its buffers to
    tracemalloc) falls well below T3.3's, with the output equal."""
    sku, D = case(3, 4, t=40, cap_days=8)
    tracemalloc.start()
    ref = t33(sku, D)
    old = tracemalloc.get_traced_memory()[1]
    tracemalloc.reset_peak()
    out = lean(monkeypatch, sku, D, 20_000)
    new = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert out == ref
    assert new < 0.5 * old, (new, old)


@pytest.mark.parametrize("cap,first", [(127, 0), (128, 0), (32767, 0), (32768, 0), (100, 300), (127, 40000)])
@pytest.mark.parametrize("shelf,regime", [(3, "free"), (0, "constrained")])
def test_the_storage_type_holds_every_state(monkeypatch, cap, first, shelf, regime):
    """test-engineer, T3.3c r1: states at the edges of each storage type, and a first morning above the
    capacity, give exactly T3.3's output (the type is chosen from the capacity and that morning's stock)."""
    sku, D = case(2, shelf, regime, t=8)
    sku = dataclasses.replace(sku, cap=cap, pack=cap, on_hand=(first,) + (0,) * (max(shelf, 1) - 1), pipeline=(0,))
    D = D * (max(cap, first) // 40)
    ref = t33(sku, D)
    assert first or any(ref["orders"])                                   # an entry of cap units is reached
    for piece in (1, 10**12):
        assert lean(monkeypatch, sku, D, piece) == ref
