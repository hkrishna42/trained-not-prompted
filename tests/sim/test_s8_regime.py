"""T2.3d: under the constrained regime every observation shows pricing_regime = 1 (test-engineer).

Spec: env_spec 1.3.5 section 10 (`pricing_regime`, shape 1: 0 free, 1 constrained), section 6 and P47;
14.1 (reset with options), 14.5 (the arm view), D-0142 (o_T). Protocol v1.6.4 4.3, the S8 check (D-0172):
"every observation's `pricing_regime` is 1" on a constrained-regime small configuration. v1.6.5 (be73a69,
D-0176) rewords the check and keeps that rule.

Why: S8 reruns every frozen arm under the constrained regime. PPO holds `pricing_regime` at 0, its
training value, so a PPO S8 episode whose held-input days fall short of its days means the observation
did not show the regime. These tests read the observation as an arm gets it, through ArmView with
train=False, on every observation o_0 to o_T of every episode: several episodes on one view, and
episodes after a reset that switches the world. Today's storegym passes them;
tests/sim/breaks_t23d.py shows each one catching deliberate breaks that hide the regime.
"""
import numpy as np
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SHOWN = {"free": [0.0], "constrained": [1.0]}  # section 10


def constrained(world):
    return {**world, "pricing_regime": "constrained"}


def episode(view, policy, seed, T, options=None):
    """o_0 to o_T of one episode played through the view."""
    obs, _ = view.reset(seed=seed, options=options)
    out = [obs]
    for t in range(T):
        obs, *_ = view.step(policy(obs, t))
        out.append(obs)
    return out


def assert_shows(observations, regime, where):
    """Exactly section 10's value, shape (1,), on every observation; no tolerance, since it is 0 or 1."""
    got = [np.asarray(o["pricing_regime"]).tolist() for o in observations]
    bad = [t for t, g in enumerate(got) if g != SHOWN[regime]]
    assert not bad, f"{where}: pricing_regime is not {SHOWN[regime]} on days {bad} of 0..{len(got) - 1}: " \
                    f"{[got[t] for t in bad]}"


@given(K.worlds(), K.policies(), st.lists(st.integers(0, 2**31), min_size=3, max_size=3, unique=True))
def test_every_observation_of_every_episode_shows_the_constrained_regime(world, pol, seeds):
    """Random small worlds (shapes, start weekdays, perishables, shifts) made constrained, three
    episodes on one view, each with a fresh policy."""
    world = constrained(world)
    view = K.sg().ArmView(K.env_for(world))
    for e, seed in enumerate(seeds):
        assert_shows(episode(view, K.make_policy(pol), seed, world["T"]), "constrained", f"episode {e}, seed {seed}")


def test_the_constrained_regime_shows_on_every_day_at_official_shapes():
    """S8's shapes (N = 50, T = 180, H = 28, F = 14): every weekday of 26 weeks, each Saturday on which a
    non-perishable may move (section 6) included, and o_T. Two episodes on one view."""
    world = constrained(K.official_size_world())
    view = K.sg().ArmView(K.env_for(world))
    for seed in (0, 1):
        assert_shows(episode(view, K.random_policy(seed), seed, world["T"]), "constrained", f"seed {seed}")


def test_the_regime_shown_follows_the_world_across_resets():
    """14.1: reset(options={"world": w}) switches world, and options without "world" keep it. Each
    episode shows its own world's regime from o_0, never the previous world's. Starting on a free world
    is the case where a regime read once and kept would hide the constrained one."""
    free = K.make_world(n=3, t=9, start_date="2013-03-04")  # a Monday, so day 5 is a Saturday
    con = constrained(K.make_world(n=3, t=9, start_date="2013-03-04", params_seed=1))
    view = K.sg().ArmView(K.env_for(free))
    plan = [("free", None, "built free"), ("constrained", {"world": con}, "switch to constrained"),
            ("constrained", {}, "options {}"), ("constrained", None, "no options"),
            ("free", {"world": free}, "switch to free"), ("constrained", {"world": con}, "switch back")]
    for e, (regime, options, label) in enumerate(plan):
        assert_shows(episode(view, K.random_policy(e), e, 9, options), regime, f"episode {e} ({label})")
