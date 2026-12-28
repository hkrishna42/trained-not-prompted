"""T2.3a, failing first: no episode starts where Q_max could bind before the capacity (test-engineer).

Spec: env_spec 1.3.6 P07 (section 15.2: Q_max "must exceed what capacity allows on any day"), section 6
(the order clip, floor(max(0, cap_i - IP_i) / pack_i) cases), section 8 step 6 (cap_i), section 13 (the
prehistory is drawn per episode), 14.7 (the seal). prof-or G1 r11 minor and the lead's note (ledger seq
929): a check "that ceil(cap_i / pack_i) is at most Q_max for every SKU in every world, sealed worlds
included". Without it, Q_max = 64 would cap every arm's orders, unrecorded, wherever capacity exceeds 64
cases, as at the +1 demand-level shift on a fast mover (prof-or's example, test 2 below).

Readings, recorded in this task's decision:
- cap_i comes from the prehistory, which depends on the seed, so the refusal comes at the latest at
  reset, before o_0: StoreEnv(world) or reset raises ValueError, and the tests accept either.
- The bound is ceil(cap_i / pack_i), as the requirement states it. At ceil(cap_i / pack_i) = Q_max the
  world loads.
- Every family: small, train, dev, and the sealed test, shift and variant worlds (in a child process
  under an official run's declaration, as test_seal.py loads them).
- A refused reset leaves no episode in progress, so step raises RuntimeError, as before any reset
  (section 9; test_interface.py's step before reset).

Every refusal is a pair, as in test_loader.py: the same world and seed with Q_max = max_i ceil(cap_i /
pack_i) loads, and with Q_max one below it is refused. So a world refused for another reason cannot make
a test pass. That maximum is read from o_0 of the same world and seed at the kit's Q_max (K.Q_KIT), which
Q_max cannot reach; Q_max sizes the action space only, so it does not move the capacity (checked).

Today's storegym has no such check, so every case fails, and fails in one way only: storegym loads a world
P07 forbids, which raises NotRefused. T2.3e (sim-engineer) adds the refusal once the post-freeze amendment
settles P07's seed dependence (D-0187, D-0188). Until then the module is xfail(raises=NotRefused,
strict=True) (prof-or T2.3a r1): a NotRefused is the expected failure; any other failure, a precondition's
included, is reported as a failure; and when the refusal lands every case passes, which strict turns into a
failure until the marker is removed (T2.3e's acceptance). `pytest --runxfail` shows the cases as they are.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
import pytest
import simkit as K
from hypothesis import example, given
from hypothesis import strategies as st

SEEDS = (0, 1, 2, 3)


class NotRefused(AssertionError):
    """storegym loaded a world P07 forbids: the refusal T2.3e adds is missing."""


pytestmark = pytest.mark.xfail(raises=NotRefused, strict=True,
                               reason="the P07 refusal is T2.3e's, after the post-freeze amendment (D-0188)")


def _refused(load, what):
    """load() builds and resets a world P07 forbids; it must raise ValueError."""
    try:
        load()
    except ValueError:
        return
    raise NotRefused(what)


def _q(world, q_max):
    w = json.loads(json.dumps(world))
    w["q_max"] = q_max
    return w


def _cases(o0):
    """max_i ceil(cap_i / pack_i) on o_0."""
    return int(np.max(np.ceil(np.asarray(o0["capacity"], dtype=float) / np.asarray(o0["case_pack"], dtype=float))))


def _need(world, seed):
    """o_0's capacity, and its maximum in cases, at the kit's Q_max."""
    o0, _ = K.env_for(_q(world, K.Q_KIT)).reset(seed=seed)
    return np.asarray(o0["capacity"], dtype=float), _cases(o0)


def _assert_pair(world, seed):
    cap, m = _need(world, seed)
    o0, _ = K.env_for(_q(world, m)).reset(seed=seed)  # at the bound: it loads, with the same capacity
    assert np.array_equal(np.asarray(o0["capacity"], dtype=float), cap), "Q_max moved the capacity"
    if m >= 2:  # Q_max is at least 1, so the refusal needs m >= 2
        _refused(lambda: K.env_for(_q(world, m - 1)).reset(seed=seed), f"loaded at Q_max = {m - 1} with {m} cases")
    return m


# A fast mover (prof-or's example): one SKU, pack 1, about 2 a day at list, D_cap 21, so about 45 cases of
# capacity at nominal, and about 90 at the +1 demand-level shift (s_D = 1, protocol 8.1).
FAST = K.make_world(n=1, t=5, w=28, h=28, f=2, d_cap=21, n_min=1, j_init=3, sku={
    "case_pack": [1], "lead_time": [1], "shelf_life": [0], "price_range": [[0, 7]],
    "log_base": [[math.log(2.0)]] * 33, "dispersion": [10.0]})


@given(K.worlds(), st.integers(0, 2**31))
@example(FAST, 0)
@example(K.with_shift(FAST, "s_D", 1.0), 0)
def test_capacity_above_q_max_cases_is_refused_and_at_q_max_it_loads(world, seed):
    """Random small worlds, every shift family among them: refused at max_i ceil(cap_i / pack_i) - 1,
    loads at it."""
    _assert_pair(world, seed)


def test_capacity_is_counted_in_cases_rounded_up():
    """The bound is ceil(cap_i / pack_i): FAST at pack 4 has a capacity that is not a whole number of
    cases (checked), so a check by floor would load it at one case below the ceiling."""
    w = {**FAST, "skus": {**FAST["skus"], "case_pack": [4]}}
    cap, _ = _need(w, 0)
    assert cap[0] % 4 != 0, ("the example needs a capacity that is not a whole number of cases", cap)
    _assert_pair(w, 0)


@pytest.mark.parametrize("seed", SEEDS)
def test_a_demand_level_shift_that_lifts_capacity_past_64_cases_is_refused(seed):
    """P07's default Q_max = 64: the fast mover loads at nominal (capacity 32 to 64 cases, checked) and its
    s_D = +1 shift, whose capacity is above 64 cases (checked at the kit's Q_max), is refused."""
    base, up = _q(FAST, 64), _q(K.with_shift(FAST, "s_D", 1.0), 64)
    o0, _ = K.env_for(base).reset(seed=seed)
    assert 32 <= _cases(o0) <= 64, ("the example needs a nominal capacity of 32 to 64 cases", _cases(o0))
    assert _need(up, seed)[1] > 64, ("the example needs more than 64 cases at the shift", _need(up, seed)[1])
    _refused(lambda: K.env_for(up).reset(seed=seed), "the s_D = +1 world loaded at Q_max = 64")


def test_a_reset_into_such_a_world_is_refused_and_leaves_no_episode():
    """14.1's world switch is a route into a world too: reset(options={"world": w}) refuses it with
    ValueError, and step then raises RuntimeError, since no episode is in progress. The pair: a reset into
    the nominal world, of the same shapes, loads."""
    base, up = _q(FAST, 64), _q(K.with_shift(FAST, "s_D", 1.0), 64)
    env = K.env_for(base)
    o0, _ = env.reset(seed=0, options={"world": base})
    env.step(K.const_policy(K.LIST, 1)(o0, 0))
    _refused(lambda: env.reset(seed=0, options={"world": up}), "a reset switched into the s_D = +1 world at Q_max = 64")
    with pytest.raises(RuntimeError):
        env.step(K.const_policy(K.LIST, 1)(o0, 0))


CHILD = """
import json, sys
import numpy as np
import storegym
out = []
for world, seed, q in json.loads(sys.argv[1]):
    world = dict(world, q_max=q)
    try:
        o0, _ = storegym.StoreEnv(world=world).reset(seed=seed)
        cap, pack = np.asarray(o0["capacity"], dtype=float), np.asarray(o0["case_pack"], dtype=float)
        out.append({"loaded": True, "cases": int(np.max(np.ceil(cap / pack)))})
    except ValueError as e:
        out.append({"loaded": False, "message": str(e)})
print(json.dumps(out))
"""


def _sealed(family):
    w = K.with_shift(FAST, "s_D", 1.0) if family == "shift" else json.loads(json.dumps(FAST))
    w.update(family=family, data_origin=K.FITTED, world_id=f"qmax-{family}", base_world_id="qmax-test" if family in ("shift", "variant") else None)
    if family == "variant":
        w["variants"] = [{"param": "P31", "value": 0.40}]
    return w


@pytest.mark.parametrize("family,kind,declared", [
    ("train", "dev", "dev"), ("dev", "dev", "dev"),
    ("test", "official", "test"), ("shift", "official", "shift"), ("variant", "official", "shift")])
def test_every_family_is_checked_sealed_worlds_included(family, kind, declared):
    """In a child process under the declaration the seal requires (14.7), as the runner sets it: the world
    at the kit's Q_max loads and gives m = max_i ceil(cap_i / pack_i); at Q_max = m it loads with m cases;
    at m - 1 it is refused with ValueError. The shift world is FAST at s_D = +1 on a test base, so at
    P07's 64 it is refused too."""
    w = _sealed(family)
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND=kind, HARNESS_WORLDS=declared)

    def child(cases):
        out = subprocess.run([sys.executable, "-c", CHILD, json.dumps(cases)], env=env, capture_output=True,
                             text=True, check=False, timeout=300)
        assert out.returncode == 0, out.stderr
        return json.loads(out.stdout.strip().splitlines()[-1])

    probe = child([[w, s, K.Q_KIT] for s in SEEDS])
    assert all(p["loaded"] for p in probe), probe
    m = [p["cases"] for p in probe]
    assert min(m) >= 2, m
    got = child([[w, s, q] for s, x in zip(SEEDS, m, strict=True) for q in (x, x - 1)])
    for s, x, at, below in zip(SEEDS, m, got[::2], got[1::2], strict=True):
        assert at == {"loaded": True, "cases": x}, (family, s, x, at)
        if below["loaded"]:
            raise NotRefused((family, s, f"loaded at Q_max = {x - 1} with {x} cases of capacity"))
    if family == "shift":
        assert min(m) > 64, m
        if any(r["loaded"] for r in child([[w, s, 64] for s in SEEDS])):
            raise NotRefused("the +1 shift loaded at Q_max = 64")
