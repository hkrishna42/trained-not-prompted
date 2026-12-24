"""T3.3: the DP engine (experiments/refdp.py) against brute force and against the simulator.

- One day's transition against simkit's pick_and_spoil and age_overnight, and against the record.
- The engine's optimal value against `bruteforce.expectimax`, a plain recursion over every price,
  order and sales outcome built on simkit's transition, on tiny instances.
- The one-dimensional path against the general one, and the planner's restrictions against the exact DP.
"""
import itertools

import numpy as np
import pytest
import simkit as K

from experiments import refdp, refmodel
from experiments.bruteforce import TINY, expectimax, sku_of, tiny


@pytest.mark.parametrize("name", sorted(TINY))
@pytest.mark.parametrize("list_only", [False, True])
def test_exact_dp_equals_brute_force_expectimax(name, list_only):
    world = TINY[name]
    for seed in (0, 1):
        sku = sku_of(world, seed, list_only=list_only)
        got = refdp.solve(sku).value0
        want = expectimax(world, seed, list_only=list_only)
        assert got == pytest.approx(want, rel=1e-9, abs=1e-9), (name, seed)


@pytest.mark.parametrize("name", ["non-perishable", "constrained-non-perishable"])
def test_the_line_path_equals_the_general_path(name):
    world = dict(TINY[name], T=40)
    world["skus"] = dict(world["skus"], log_base=[[0.7]] * (8 + 40))
    world["calendar"] = {"events": [[0, 0]] * 44, "snap": [0] * 44}
    for seed in (0, 3):
        sku = sku_of(world, seed)
        a, b = refdp.solve(sku), refdp.solve(sku, line=False)
        assert a.value0 == pytest.approx(b.value0, rel=1e-10)


def test_one_day_matches_simkits_transition():
    """post_sale and next_state against pick_and_spoil and age_overnight on random states."""
    rng = np.random.default_rng(0)
    for S, L, phi in [(3, 1, 0.0), (4, 2, 0.5), (1, 1, 0.0), (0, 3, 0.0), (5, 1, 1.0)]:
        world = tiny(shelf_life=[S], lead_time=[L], picking_share=phi)
        sku = sku_of(world, 0)
        for _ in range(200):
            oh = rng.integers(0, 4, max(S, 1))
            pipe = rng.integers(0, 3, L - 1) * sku.pack
            s = int(rng.integers(0, oh.sum() + 1))
            q = int(rng.integers(0, 3))
            X = np.concatenate([oh, pipe])[None, :].astype(np.int64)
            Z, z, end = refdp.post_sale(sku, X, np.array([s]))
            nxt = refdp.next_state(sku, Z, np.array([q]), np.array([5]))[0]
            row = np.zeros(61)
            row[:len(oh)] = oh
            left, zz = K.pick_and_spoil(row, s, S, phi)
            aged = K.age_overnight(left)
            aged[0] += q * sku.pack if L == 1 else pipe[-1]
            want = list(aged[:S]) if S else [aged.sum()]
            want += ([q * sku.pack] + list(pipe[:-1])) if L > 1 else []
            assert (z[0], end[0]) == (zz, left.sum())
            assert nxt.tolist() == want


@pytest.mark.parametrize("name", ["perishable-S3-phi", "non-perishable-L2", "perishable-L2-costs"])
def test_the_engine_replays_the_record(name):
    """For a random policy in the simulator, the engine's transition at the record's sales, order and
    price gives the record's write-off and end stock and the next morning's observed state."""
    world = dict(TINY[name], T=12)
    world["skus"] = dict(world["skus"], log_base=[[0.4]] * (world["W"] + 12))
    world["calendar"] = {"events": [[0, 0]] * 16, "snap": [0] * 16}
    env = K.env_for(world)
    ep = K.rollout(env, K.random_policy(5, q_max=3), 2, 12)
    rec = ep.record
    for t in range(12):
        obs = ep.obs[t]
        sku = refmodel.skus(obs, {**env.privileged("model"), "t": t}, q_max=world["q_max"])[0]
        X = refdp._x0(sku)[None, :]
        Z, z, end = refdp.post_sale(sku, X, np.array([int(rec["sales"][t, 0])]))
        assert (z[0], end[0]) == (rec["spoiled"][t, 0], rec["on_hand_end"][t, 0])
        nxt = refdp.next_state(sku, Z, np.array([int(rec["order_placed"][t, 0])]), np.array([5]))[0]
        tomorrow = refmodel.skus(ep.obs[t + 1], {**env.privileged("model"), "t": t + 1}, q_max=world["q_max"])[0]
        assert nxt.tolist() == list(tomorrow.on_hand) + list(tomorrow.pipeline)


def test_a_planning_capacity_restricts_and_never_helps():
    """cap_plan only removes orders, so V falls or stays; at the full capacity it is the exact DP."""
    world = dict(tiny(t=30, mean=2.0, shelf_life=[4], d_cap=6), T=30)
    world["skus"] = dict(world["skus"], log_base=[[0.7]] * 38)
    world["calendar"] = {"events": [[0, 0]] * 34, "snap": [0] * 34}
    sku = sku_of(world, 1)
    exact = refdp.solve(sku).value0
    vals = [refdp.solve(sku, cap_plan=c).value0 for c in range(sku.pack, sku.cap + 1, sku.pack)]
    assert all(v <= exact + 1e-9 for v in vals)
    assert all(b >= a - 1e-9 for a, b in itertools.pairwise(vals))
    assert refdp.solve(sku, cap_plan=sku.cap).value0 == pytest.approx(exact, rel=1e-12)


def test_tail_truncation_moves_the_value_by_almost_nothing():
    world = dict(tiny(t=30, mean=3.0, shelf_life=[3], d_cap=8), T=30)
    world["skus"] = dict(world["skus"], log_base=[[1.1]] * 38)
    world["calendar"] = {"events": [[0, 0]] * 34, "snap": [0] * 34}
    sku = sku_of(world, 0)
    exact, cut = refdp.solve(sku).value0, refdp.solve(sku, tail=1e-12).value0
    assert abs(exact - cut) <= 1e-8 * max(1.0, abs(exact))
