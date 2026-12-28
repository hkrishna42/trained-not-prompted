"""T2.3e: the opening position and the capacity are at most Q_max cases (test-engineer, before the code).

Spec: env_spec 1.4.0 section 8, steps 5 and 6; section 6 (Q_max "never binds before the capacity, in any
world and for any seed"); 15.2 P07; section 16 item 5; L11 (D-0361, from prof-or's ledger event 2442). The
opening position is what day 0 starts with, on hand and on order.

Until D-0361 this file asked that storegym refuse a world whose capacity exceeds Q_max cases (T2.3a: D-0187,
D-0188). No text in force has that rule. Nothing is refused, so no case here is an expected failure (event
3540).

"Out of reach" below is the same world and seed at the kit's Q_max (K.Q_KIT), which no world here gets near:
capacity and opening position are then what they were before D-0361. The rule on random small worlds, worked
out from the prehistory by the kit's oracles, is test_stock.py's test_initial_state.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SEEDS = (0, 1, 2, 3)


def _q(world, q_max):
    return {**world, "q_max": q_max}


def _capacity(world, seed, q_max):
    return K.env_for(_q(world, q_max)).reset(seed=seed)[0]["capacity"].tolist()


# ------------------------------------------------------------------------------- the opening position by hand
# With this pack and a dispersion of 1e6, a day whose mean is c - 1/2 cases needs c cases whatever its shock (c up to 32).
PACK = 100_000
HAND = {  # in cases: {what: (lead time, demand of days -7 to -1, receipts of age 3, 2 and 1, orders of days -L to -1)}
    "exactly Q_max cases, so unchanged": (1, [9, 11, 8, 12, 20, 14, 15], [20, 14, 15], [15]),
    "one case over, which the order of day -1 loses": (1, [9, 11, 8, 12, 21, 14, 15], [21, 14, 15], [14]),
    "far over at 7 days, with a whole shelf and no newest orders": (7, [9, 11, 8, 12, 7, 10, 13], [7, 10, 13], [9, 11, 8, 6, 0, 0, 0]),
    "a shelf that is over by itself, so its newest receipt is cut": (2, [9, 11, 8, 12, 30, 25, 20], [30, 25, 9], [0, 0]),
}


@pytest.mark.parametrize("case", HAND)
def test_the_opening_position_by_hand(case):
    """Section 8, step 5, at Q_max = 64 (event 2442's cases, and a shelf that is over by itself). The units keep
    their place in the order in which they reach the shelf, and the last ones over 64 cases are dropped: they
    are not on hand, not on order, and never arrive. D_cap is 1, so capacity is the opening position."""
    lead, demand, received, ordered = HAND[case]
    w = K.make_world(n=1, t=7, w=7, h=7, q_max=64, d_cap=1, j_init=3, sku={
        "case_pack": [PACK], "lead_time": [lead], "shelf_life": [0], "dispersion": [1e6],
        "log_base": [[math.log((c - 0.5) * PACK)] for c in [*demand, *[1] * 7]]})
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST, 0), 0, 7)
    o = ep.obs[0]
    assert np.ceil(o["sales_hist"][0] / PACK).tolist() == demand, "precondition"
    assert (o["on_hand"][0, :4] / PACK).tolist() == [ordered[0], *received[::-1]]  # day -L's order arrives on day 0
    assert (o["pipeline"][0, :lead - 1] / PACK).tolist() == ordered[:0:-1]
    assert (ep.record["arrivals"][:lead, 0] / PACK).tolist() == ordered
    assert ep.record["on_hand_initial"][0] / PACK == sum(received)
    position = o["on_hand"].sum() + o["pipeline"].sum()
    assert position / PACK == 64 and position <= o["capacity"][0] == 64 * PACK


# --------------------------------------------------------------------------------- a fast mover, in every family
# prof-or's example: one SKU, pack 1, about 2 a day at list, D_cap 21, so about 45 cases of capacity at nominal,
# and about 90 at the +1 demand-level shift (s_D = 1, protocol 8.1).
FAST = K.make_world(n=1, t=5, w=28, h=28, f=2, d_cap=21, n_min=1, j_init=3, sku={
    "case_pack": [1], "lead_time": [1], "shelf_life": [0], "price_range": [[0, 7]],
    "log_base": [[math.log(2.0)]] * 33, "dispersion": [10.0]})
UP = K.with_shift(FAST, "s_D", 1.0)


@pytest.mark.parametrize("seed", SEEDS)
def test_a_demand_shift_that_lifts_capacity_past_64_cases_loads_with_64(seed):
    """At P07's 64 the nominal world keeps its capacity. The shifted one, above 64 cases out of reach (both
    checked), loads with 64, from the constructor and by reset(options={"world": w}) (14.1) alike, and its
    episode goes on."""
    nominal, shifted = (_capacity(w, seed, K.Q_KIT) for w in (FAST, UP))
    assert nominal[0] <= 64 < shifted[0], ("the example needs these", nominal, shifted)
    assert _capacity(FAST, seed, 64) == nominal and _capacity(UP, seed, 64) == [64]
    env = K.env_for(_q(FAST, 64))
    env.reset(seed=seed)
    o0, _ = env.reset(seed=seed, options={"world": _q(UP, 64)})
    assert K.digest(o0) == K.digest(K.env_for(_q(UP, 64)).reset(seed=seed)[0])
    env.step(K.const_policy(K.LIST, 64)(o0, 0))


CHILD = """
import json, sys
import storegym
def cases(world, seed, q_max):
    o, _ = storegym.StoreEnv(world={**world, "q_max": q_max}).reset(seed=seed)
    return [float(units[0] / o["case_pack"][0]) for units in (o["capacity"], o["on_hand"].sum(1) + o["pipeline"].sum(1))]
world, seeds, q_maxes = json.loads(sys.argv[1])
print(json.dumps([[cases(world, s, q) for s in seeds] for q in q_maxes]))
"""


@pytest.mark.parametrize("family,kind,declared", [
    ("train", "dev", "dev"), ("dev", "dev", "dev"),
    ("test", "official", "test"), ("shift", "official", "shift"), ("variant", "official", "shift")])
def test_every_family_keeps_the_bound_sealed_worlds_included(family, kind, declared):
    """In a child process under the declaration the seal requires (14.7), as the runner sets it: capacity and
    opening position are what they are out of reach, or Q_max cases if that is less. At 4 both are cut in every
    family (checked), at P07's 64 the capacity of the shift world, which is FAST at s_D = +1."""
    w = {**(UP if family == "shift" else FAST), "family": family, "data_origin": K.FITTED, "world_id": f"qmax-{family}"}
    if family in ("shift", "variant"):
        w["base_world_id"] = "qmax-test"
    if family == "variant":
        w["variants"] = [{"param": "P31", "value": 0.40}]
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND=kind, HARNESS_WORLDS=declared)
    out = subprocess.run([sys.executable, "-c", CHILD, json.dumps([w, SEEDS, [K.Q_KIT, 64, 4]])], env=env,
                         capture_output=True, text=True, check=False, timeout=300)
    assert out.returncode == 0, out.stderr
    free, at_64, at_4 = np.array(json.loads(out.stdout.strip().splitlines()[-1]))
    assert free.min() > 4 and (free[:, 0].min() > 64) == (family == "shift"), ("the example needs these", free)
    assert np.array_equal(at_64, np.minimum(free, 64)) and np.array_equal(at_4, np.minimum(free, 4)), (free, at_64, at_4)


# --------------------------------------------------------------------------------- what the bound is for
def test_from_an_empty_position_the_capacity_and_not_q_max_ends_the_order():
    """Section 6: with nothing on hand and nothing on order, an order of Q_max cases leaves no room for one case
    more. The item lives one day and arrives after one, so without an order on day 0 day 1 opens empty (checked)."""
    w = _q({**UP, "skus": {**UP["skus"], "shelf_life": [1]}}, 64)
    ep = K.rollout(K.env_for(w), lambda obs, t: K.const_policy(K.LIST, 64 if t == 1 else 0)(obs, t), 0, w["T"])
    o = ep.obs[1]
    assert not o["on_hand"].any() and not o["pipeline"].any(), "precondition"
    assert ep.record["order_placed"][1, 0] == o["capacity"][0] // o["case_pack"][0]


@given(K.worlds(), st.integers(0, 2**31))
def test_a_sku_within_q_max_cases_comes_out_as_if_there_were_no_bound(world, seed):
    """Section 8, step 5: such a SKU "is unchanged", also beside SKUs that are cut. It is one whose capacity out
    of reach is at most Q_max cases, since no opening position lies above that. Q_max is the store's smallest
    capacity here, rounded up to whole cases, so one SKU only just fits. Everything the observations and the
    record hold for such a SKU is compared. Of the others only the stock, the orders and the capacity of day 0
    move: their history stays "as drawn" (step 7), and so does their demand on every later day (section 13)."""
    n, T = world["N"], world["T"]
    q_max = min(math.ceil(c / p) for c, p in zip(_capacity(world, seed, K.Q_KIT), world["skus"]["case_pack"], strict=True))
    free, now = (K.rollout(K.env_for(_q(world, q)), K.random_policy(seed, q_max), seed, T) for q in (K.Q_KIT, q_max))
    within = free.obs[0]["capacity"] <= q_max * free.obs[0]["case_pack"]
    moved = {name for name, x in free.obs[0].items() if not np.array_equal(x, now.obs[0][name])}
    assert moved <= {"on_hand", "pipeline", "capacity"}, moved
    assert np.array_equal(free.record["demand"], now.record["demand"]), "the bound moves a draw"
    for a, b in zip(free.obs, now.obs, strict=True):
        for name, x in a.items():
            rows = within if len(x) == n else slice(None)
            assert np.array_equal(x[rows], b[name][rows]), name
    of_skus = {(T, n): (slice(None), within), (n,): within, (n, len(K.GRID)): within}
    for name, x in free.record.items():
        if np.shape(x) in of_skus and name not in ("reward", "cash"):  # those two are the store's sums
            rows = of_skus[np.shape(x)]
            np.testing.assert_array_equal(np.asarray(x)[rows], np.asarray(now.record[name])[rows], name)
