"""D-0294: hindsight's exact route (refmip._exact) builds each day's rows in pieces, for memory only.
Its output must be exactly, with ==, the output of one piece as large as the whole layer."""
import itertools

import numpy as np
import pytest
import simkit as K

from experiments import refdp, refmip, refmodel

KEYS = ("bound", "dual", "incumbent", "method", "status", "prices", "orders")


def case(lead, shelf, regime="free", zero_days=False):
    world = K.make_world(n=1, t=18, w=10, h=10, q_max=64, d_cap=5, pricing_regime=regime, start_date="2013-03-01",
                         sku={"shelf_life": [shelf], "lead_time": [lead], "case_pack": [2], "price_range": [[3, 6]],
                              "log_base": [[1.0]] * 28})
    env = K.env_for(world)
    obs, _ = env.reset(seed=1)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv)[:, 0, :].astype(np.int64)
    if zero_days:                                   # no demand every other day: many actions tie in value
        D[::2] = 0
    return refmodel.skus(obs, priv, q_max=world["q_max"])[0], D


CASES = [(1, 3, "free", False), (3, 3, "free", False), (2, 0, "constrained", False), (1, 3, "free", True),
         (3, 2, "constrained", True), (4, 2, "free", False)]


def run(monkeypatch, sku, D, piece, dp_work=refmip.DP_WORK):
    monkeypatch.setattr(refmip, "PIECE_ROWS", piece)
    out = refmip._exact(sku, D, dp_work)
    return {k: out[k] for k in KEYS}


@pytest.mark.parametrize("lead,shelf,regime,zero_days", CASES)
def test_pieces_give_exactly_the_one_piece_output(monkeypatch, lead, shelf, regime, zero_days):
    sku, D = case(lead, shelf, regime, zero_days)
    assert sku.hold == (regime == "constrained" and shelf == 0)
    whole = run(monkeypatch, sku, D, 10**12)
    for piece in (7, 50):
        assert run(monkeypatch, sku, D, piece) == whole


@pytest.mark.parametrize("lead,shelf", [(3, 3), (4, 2)])
def test_the_switch_to_the_programme_comes_at_the_same_work(monkeypatch, lead, shelf):
    """The smallest dp_work at which the exact route completes, found with one piece, is the same in
    pieces: one unit below it, both raise TooBig and bound() goes on to route 3."""
    sku, D = case(lead, shelf)
    lo, hi = 1, refmip.DP_WORK
    monkeypatch.setattr(refmip, "PIECE_ROWS", 10**12)
    while lo < hi:
        mid = (lo + hi) // 2
        try:
            refmip._exact(sku, D, mid)
            hi = mid
        except refdp.TooBig:
            lo = mid + 1
    for piece in (10**12, 5):
        monkeypatch.setattr(refmip, "PIECE_ROWS", piece)
        refmip._exact(sku, D, lo)
        with pytest.raises(refdp.TooBig):
            refmip._exact(sku, D, lo - 1)


def test_the_pieces_cover_every_state_once_and_respect_the_size():
    sku, _ = case(3, 3)
    X = np.array(refdp.enumerate_states(sku, sku.cap, sku.cap, None))[:200]
    for size in (1, 50, 10**9):
        refmip.PIECE_ROWS, keep = size, refmip.PIECE_ROWS
        try:
            p = refmip._pieces(sku, 0, X)
        finally:
            refmip.PIECE_ROWS = keep
        assert p[0][0] == 0 and p[-1][1] == len(X) and all(b == c for (_, b), (c, _) in itertools.pairwise(p))
        n = len(sku.allowed) * (refdp._qmax(sku, X, sku.cap) + 1)
        assert all(n[a:b].sum() <= size + n.max() for a, b in p)
