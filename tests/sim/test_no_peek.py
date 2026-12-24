"""No peeking (item 10; section 11 items 1, 2 and 5). Perturb what lies after day t and check that
every observation, `info`, baseline action and reward up to t is unchanged.

Shocks act on the agent only through demand, and the simulator offers no way to inject shocks, so
"changing shocks after t" is tested through demand: the demand parameters of days after t are moved
by a factor of 50 either way, which changes every later demand that the shocks could produce."""
import json

import numpy as np
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)


def _copy(world):
    return json.loads(json.dumps(world))


def _same_up_to(a, b, t):
    """Observations o_0..o_{t+1}, actions and infos of days 0..t+1, rewards of days 0..t.
    o_{t+1} is emitted before day t+1's demand is drawn (section 3), so it must not move either."""
    for s in range(t + 2):
        assert K.digest(a.obs[s]) == K.digest(b.obs[s]), f"observation {s}"
        assert K.digest(a.infos[s]) == K.digest(b.infos[s]), f"info {s}"
    for s in range(min(t + 2, len(a.actions))):
        assert K.digest(a.actions[s]) == K.digest(b.actions[s]), f"action {s}"
    assert a.rewards[: t + 1] == b.rewards[: t + 1]


def future_perturbed(world, t, factor):
    """The same world with every demand parameter of days after t moved by exp(factor)."""
    other = _copy(world)
    lb = np.asarray(other["skus"]["log_base"])
    lb[world["W"] + t + 1:] += factor
    other["skus"]["log_base"] = lb.tolist()
    return other


# Every policy built from observations goes through this test. Today that is the test kit's random,
# naive (protocol 4.5) and constant-price policies. The real baselines reuse _same_up_to and
# future_perturbed as they land: random, naive and base-stock (T2.8), H* (T3.1, its own no-peek test
# under protocol 10.10), pto (T3.2), oracle and oracle-list with their privileged channel stated as
# their extra information (T3.3), the PPO policy wrapper (T3.4).
BASELINES = ["random", "naive", "const"]


@given(K.worlds(), st.sampled_from(BASELINES), SEEDS, st.data())
def test_future_demand_parameters_do_not_reach_the_past(world, kind, seed, data):
    if world["T"] < 2:
        return
    t = data.draw(st.integers(0, world["T"] - 2))
    factor = data.draw(st.sampled_from([np.log(50.0), -np.log(50.0)]))
    other = future_perturbed(world, t, factor)
    pol = (kind, seed % 8 if kind == "const" else seed)
    a = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    b = K.rollout(K.env_for(other), K.make_policy(pol), seed, world["T"])
    _same_up_to(a, b, t)
    assert not np.allclose(a.record["static_profit"], b.record["static_profit"], equal_nan=True), \
        "the perturbation must reach the simulator"


@given(K.worlds(), SEEDS, st.data())
def test_calendar_beyond_the_lookahead_is_not_seen(world, seed, data):
    """Section 11 item 2: the only future information is the public calendar for F days."""
    if world["T"] < 2:
        return
    t = data.draw(st.integers(0, world["T"] - 2))
    other = _copy(world)
    cut = t + world["F"]  # o_t shows days t..t+F-1
    for key in ("events", "snap"):
        rows = np.asarray(other["calendar"][key])
        rows[cut:] = 1 - rows[cut:]
        other["calendar"][key] = rows.tolist()
    a = K.rollout(K.env_for(world), K.random_policy(seed), seed, world["T"])
    b = K.rollout(K.env_for(other), K.random_policy(seed), seed, world["T"])
    for s in range(t + 1):
        assert K.digest(a.obs[s]) == K.digest(b.obs[s]), s
    assert K.digest(a.record["demand"]) == K.digest(b.record["demand"]), \
        "in a resolved world the calendar is shown, demand comes from log_base"


@given(K.worlds(), SEEDS, st.data())
def test_the_episode_length_does_not_reach_observations(world, seed, data):
    """Section 11 item 5, D-0046: no day index or episode length. A world and the same world cut to
    a shorter T show the same observations, demand and rewards on their common days, so nothing
    before the end reveals T. Reading recorded with T2.2: U_{d,i} depends on (world key, seed, d, i)
    and not on T (section 13 indexes it by day)."""
    T2 = world["T"]
    if T2 < 2:
        return
    T1 = data.draw(st.integers(1, T2 - 1))
    short = _copy(world)
    short["T"] = T1
    short["terminal_value"] = 1.0
    world = dict(world, terminal_value=1.0)
    short["skus"]["log_base"] = short["skus"]["log_base"][: world["W"] + T1]
    short["calendar"] = {k: v[: T1 + world["F"]] for k, v in short["calendar"].items()}
    a = K.rollout(K.env_for(short), K.random_policy(seed), seed, T1)
    b = K.rollout(K.env_for(world), K.random_policy(seed), seed, T2)
    for s in range(T1):
        assert K.digest(a.obs[s]) == K.digest(b.obs[s]), s
    assert np.array_equal(a.record["demand"], b.record["demand"][:T1])
    assert a.rewards == b.rewards[:T1]
