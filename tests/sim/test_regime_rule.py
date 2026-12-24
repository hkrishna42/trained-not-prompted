"""T2.3a: the pricing_regime field and the pricing rule the store enforces agree within one episode
(prof-or T2.3d r1 minor 4; lead note, ledger seq 985). test-engineer.

Spec: env_spec 1.3.6 section 10 (`pricing_regime`: 0 free, 1 constrained), section 6 and P47 (the two
rules), 14.1 (reset with options), 14.5 (the arm view). T2.3d's tests (test_s8_regime.py) check the
field and test_bounds.py checks the rule against the world dict. Neither checks that the two agree: a
store that shows one world's regime and enforces another's (after a reset that switches the world, say)
passes both. Here the rule is read from the field, as an arm in S8 reads it.

Everything is read through ArmView(env), train=False, as an arm gets it. On day t, the field in o_t
names the rule; the index the store applied is read back from o_{t+1}'s price_hist, whose last column is
day t's multiplier (section 10); it must equal section 6's rule for the regime the field showed, at the
index the arm requested and yesterday's applied index (list on day 0, section 8).
"""
import dataclasses

import numpy as np
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

REGIME = {(0.0,): "free", (1.0,): "constrained"}  # section 10


def _applied(obs_next):
    """Day t's applied grid index, from o_{t+1}'s price history (multipliers 0.50 .. 1.20 in tenths)."""
    return np.rint(np.asarray(obs_next["price_hist"], dtype=float)[:, -1] * 10).astype(int) - 5


def _play(view, world, policy, seed, options=None):
    """One episode through the view. Returns, per day, (regime the field showed, requested, applied)."""
    obs, _ = view.reset(seed=seed, options=options)
    days = []
    for t in range(world["T"]):
        shown = REGIME[tuple(np.asarray(obs["pricing_regime"], dtype=float).tolist())]
        action = policy(obs, t)
        obs, *_ = view.step(action)
        days.append((shown, np.asarray(action["price"]), _applied(obs)))
    return days


def _rule(world, regime, t, requested, prev):
    return K.expected_price_index(dataclasses.replace(K.full_truth(world), regime=regime), t, requested, prev)


def _assert_agree(world, days, where):
    """Every day: the store applied the rule of the regime its field showed that morning. Returns the
    number of SKU-days on which the other regime's rule would have given another index (the test's
    power on this episode)."""
    prev, differ = np.full(world["N"], K.LIST), 0
    assert len({shown for shown, _, _ in days}) == 1, f"{where}: the field changed within the episode"
    for t, (shown, req, got) in enumerate(days):
        want = _rule(world, shown, t, req, prev)
        assert np.array_equal(got, want), f"{where}, day {t}: the field shows {shown!r}, the store applied " \
                                          f"{got.tolist()}, {shown!r}'s rule gives {want.tolist()} (asked {req.tolist()})"
        other = _rule(world, "free" if shown == "constrained" else "constrained", t, req, prev)
        differ += int(np.sum(other != want))
        prev = got
    return differ


@given(K.worlds(), K.policies(), st.sampled_from(["free", "constrained"]), st.integers(0, 2**31))
def test_the_store_enforces_the_rule_its_field_shows(world, pol, regime, seed):
    """Random small worlds (shapes, start weekdays, perishables, shifts) in either regime."""
    world = {**world, "pricing_regime": regime}
    view = K.sg().ArmView(K.env_for(world))
    days = _play(view, world, K.make_policy(pol), seed)
    assert days[0][0] == regime, f"the field shows {days[0][0]!r} on a {regime!r} world"
    _assert_agree(world, days, f"{regime} world, seed {seed}")


def test_field_and_rule_agree_across_resets_that_switch_the_world():
    """14.1: reset(options={"world": w}) switches world; options without "world" keep it. Each episode's
    field and rule are its own world's, never the previous world's. The worlds start on a Monday, so
    day 5 is a Saturday, and every SKU's range reaches above list, so the two rules differ on most days;
    the test checks that they differed in every episode, or it could not have caught a swap."""
    sku = {"shelf_life": [0, 3, 0], "price_range": [[0, 7], [0, 7], [2, 6]]}
    free = K.make_world(n=3, t=9, start_date="2013-03-04", sku=sku)
    con = {**K.make_world(n=3, t=9, start_date="2013-03-04", params_seed=1, sku=sku), "pricing_regime": "constrained"}
    view = K.sg().ArmView(K.env_for(free))
    plan = [(free, None, "built free"), (con, {"world": con}, "switch to constrained"), (con, {}, "options {}"),
            (con, None, "no options"), (free, {"world": free}, "switch to free"), (con, {"world": con}, "switch back")]
    for e, (world, options, label) in enumerate(plan):
        days = _play(view, world, K.random_policy(e), e, options)
        assert days[0][0] == world["pricing_regime"], (e, label, days[0][0])
        assert _assert_agree(world, days, f"episode {e} ({label})") > 0, f"episode {e} ({label}): no day tells the rules apart"
