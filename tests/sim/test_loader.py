"""The world loader's refusals that T2.2 left untested (T2.3b): D-0148 (4) and section 16 item 25's
dispersion floor.

Spec: docs/env_spec.md version 1.3.4, sha256 e59efdb33c5059dddbf45e4573c08d033ae59f61923d38d5b7860ed4a586a59b
(commit 9536045). Protocol v1.6.0. Spec items are env_spec section 16.

D-0148 (4) records what storegym.load_world refuses, with ValueError, where env_spec leaves the reading
to the implementer. test-engineer's T2.3 review (r1, major 1) found these refusals untested: a mutant
that drops any one of them passed all 246 gating tests (R-20261224-032634-3a8e84).

Every refusal is a pair: a world that loads, and the same world with one thing changed, which must be
refused. So a world refused for some other reason cannot make a test pass.
"""
import json
import os
import subprocess
import sys

import numpy as np
import pytest
import simkit as K

K_MIN = 0.01  # env_spec 5.1 (D-0157)


def _copy(world, **store):
    w = json.loads(json.dumps(world))
    w.update(store)
    return w


def _with_sku(world, **fields):
    w = json.loads(json.dumps(world))
    w["skus"].update(fields)
    return w


def _assert_pair(good, bad):
    K.sg().load_world(good)
    with pytest.raises(ValueError):
        K.sg().load_world(bad)


BASE = K.make_world(n=3, t=4, w=6, h=6)  # lead times 1, 2, 3; shelf lives 3, 0, 5; J_init 3
NP = K.make_world(n=1, t=3, w=3, h=3, sku={"lead_time": [1], "shelf_life": [0]}, j_init=3)  # one non-perishable


# ------------------------------------------------------------------------------------ D-0148 (4)
PAIRS = {
    # P04: the history window lies inside the prehistory
    "H above W": (K.make_world(w=6, h=6), K.make_world(w=6, h=7)),
    # Section 8: the prehistory holds the longest true lead time's orders and J_init's cohorts
    "W below the true lead time": (_with_sku(NP, lead_time=[3]), _with_sku(NP, lead_time=[4])),
    "W below the true lead time under d_L": (
        K.with_shift(_with_sku(NP, lead_time=[1]), "d_L", 2),   # true 3 = W
        K.with_shift(_with_sku(NP, lead_time=[2]), "d_L", 2)),  # book 2 fits, true 4 does not
    "W below J_init": (NP, _copy(NP, j_init=4)),
    "W below J_init of a non-perishable": (            # a perishable's J is min(J_init, S - 1) = 2
        _with_sku(_copy(NP, j_init=4), shelf_life=[3]), _copy(NP, j_init=4)),
    # Section 16 item 18: book prices are whole cents
    "list price not whole cents": (BASE, _with_sku(BASE, list_price=[2.495, 5.00, 0.99])),
    "unit cost not whole cents": (BASE, _with_sku(BASE, unit_cost=[1.494, 3.75, 0.54])),
    # Section 6: index 5 (list) is always allowed
    "price range below list": (_with_sku(BASE, price_range=[[5, 5]] * 3),
                               _with_sku(BASE, price_range=[[0, 4], [3, 6], [5, 5]])),
    "price range above list": (_with_sku(BASE, price_range=[[5, 7]] * 3),
                               _with_sku(BASE, price_range=[[6, 7], [3, 6], [5, 5]])),
    # D-0109: the world is JSON-native
    "a NumPy array": (BASE, _copy(BASE, skus=dict(BASE["skus"], log_base=np.asarray(BASE["skus"]["log_base"])))),
    "a NumPy integer": (BASE, _copy(BASE, skus=dict(BASE["skus"], case_pack=[np.int64(x) for x in BASE["skus"]["case_pack"]]))),
    "a NaN": (BASE, _with_sku(BASE, log_base=[[float("nan")] * 3] + BASE["skus"]["log_base"][1:])),
}
# 5.2 step 4: an edge or wrong-sign SKU has r = 1 in every world; data and weak SKUs are drawn
for _src in ("edge_inelastic", "edge_elastic", "wrong_sign"):
    PAIRS[f"{_src} with r other than 1"] = (
        _with_sku(BASE, source=[_src, "data", "weak"], draw_r=[1.0, 1.1, 0.9]),
        _with_sku(BASE, source=[_src, "data", "weak"], draw_r=[1.1, 1.1, 0.9]))
# Section 12: s_b, f_S > 0; s_D, s_c > -1; d_L a whole number of days. f_S = 0 is left out: dividing by it
# gives an infinite shelf life whose cast to an integer is platform-dependent, so the shape check may or
# may not refuse it after a domain check that failed, and no break could show the test catching anything.
for _fac, _ok, _bad in [("s_b", 3.0, 0.0), ("s_b", 3.0, -1.0), ("f_S", 2.0, -0.5),
                        ("s_D", 1.0, -1.0), ("s_D", 1.0, -1.5), ("s_c", 3 / 7, -1.0), ("d_L", 2, 1.5)]:
    PAIRS[f"{_fac} = {_bad}"] = (K.with_shift(BASE, _fac, _ok), K.with_shift(BASE, _fac, _bad))
PAIRS["an unknown shift factor"] = (K.with_shift(BASE, "s_c", 3 / 7), K.with_shift(BASE, "s_x", 1.0))


@pytest.mark.parametrize("case", sorted(PAIRS))
def test_loader_refuses(case):
    """D-0148 (4): load_world raises ValueError for each world it refuses; the paired world, which
    differs in the one thing named, loads."""
    _assert_pair(*PAIRS[case])


# Family consistency (D-0148 (4); sections 12, 12.1, 14.7): a shifted test world is a shift world, so the
# family the seal reads always says what the world is. Test, shift and variant worlds load only in an
# official run that declares them, so each case runs in a fresh process with the runner's variables
# set before storegym is imported, as test_seal.py does.
PROBE = """
import json, sys
import storegym
out = []
for world in json.loads(sys.argv[1]):
    try:
        storegym.load_world(world)
        out.append("loaded")
    except Exception as e:
        out.append(type(e).__name__)
print(json.dumps(out))
"""


def _family(family, shift=None, variant=None):
    w = K.make_world(family=family, world_id=f"fam-{family}", base_world_id="fam-base")
    w["shift"] = shift
    w["variants"] = [variant] if variant else []
    return w


SHIFT = {"factor": "s_c", "value": 3 / 7}
VARIANT = {"param": "P31", "value": 0.40}
FAMILY_CASES = {  # declared worlds: [(world, outcome)]
    "test": [(_family("test"), "loaded"),
             (_family("test", shift=SHIFT), "ValueError"),     # the seal hole D-0148 (4) closes
             (_family("test", variant=VARIANT), "ValueError")],
    "shift": [(_family("shift", shift=SHIFT), "loaded"),
              (_family("shift"), "ValueError"),
              (_family("shift", variant=VARIANT), "ValueError"),
              (_family("variant", variant=VARIANT), "loaded"),
              (_family("variant"), "ValueError"),
              (_family("variant", shift=SHIFT), "ValueError")],
}


@pytest.mark.parametrize("declared", sorted(FAMILY_CASES))
def test_loader_refuses_a_family_that_contradicts_the_world(declared):
    """D-0148 (4): in an official run that declares the family, so the seal lets it through, the loader
    still refuses a test world carrying a shift or a variant, a shift world without a shift factor and a
    variant world without its one variant. Without the first rule, a test-declared official run would
    be served a shifted world (T2.3 r1 mutant d0148-test-world-with-shift-accepted)."""
    worlds, want = zip(*FAMILY_CASES[declared], strict=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND="official", HARNESS_WORLDS=declared)
    out = subprocess.run([sys.executable, "-c", PROBE, json.dumps(worlds)], env=env, capture_output=True,
                         text=True, check=False, timeout=300)
    assert out.returncode == 0, out.stderr
    got = json.loads(out.stdout.strip().splitlines()[-1])
    assert got == list(want), [(w["family"], w["shift"], w["variants"], g) for w, g in zip(worlds, got, strict=True)]


# --------------------------------------------------------------- item 25: the dispersion floor
@pytest.mark.parametrize("k", [0.0099, float(np.nextafter(K_MIN, 0.0)), 1e-3, 1e-6])
def test_loader_refuses_dispersion_below_k_min(k):
    """Item 25 and section 5.1 (D-0157): a world with one SKU's k_i below k_min = 0.01 is refused, by
    load_world and so by StoreEnv. Below the floor a draw at the top shock cell can take minutes."""
    bad = _with_sku(BASE, dispersion=[2.0, k, 5.0])
    with pytest.raises(ValueError):
        K.sg().load_world(bad)
    with pytest.raises(ValueError):
        K.env_for(bad)


def test_loader_accepts_dispersion_at_k_min():
    """Item 25: k_min itself is accepted, for every SKU, and the world runs."""
    w = _with_sku(BASE, dispersion=[K_MIN] * 3)
    K.sg().load_world(w)
    ep = K.rollout(K.env_for(w), K.random_policy(1), 0, w["T"])
    assert np.all(np.isfinite(ep.record["demand"])) and np.all(np.isfinite(ep.record["reward"]))
