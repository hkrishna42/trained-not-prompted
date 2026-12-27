"""T3.3: the three reference arms as the runner would play them (env_spec 14.5): an arm view, and a
`privileged` handle of the arm's own kind only. These play the arms in the simulator and check what
each claims: the oracle's own expected value is its mean profit; no arm beats hindsight on a pair."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest
import simkit as K

import storegym
from experiments import refdp, refmodel

ARMS = {"oracle": "model", "oracle-list": "model", "hindsight": "hindsight"}
DIR = Path(__file__).resolve().parents[1] / "arms"


def load(arm):
    path = DIR / f"{arm.replace('-', '_')}.py"
    spec = importlib.util.spec_from_file_location(f"arm_{arm}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def play(arm, world, seed):
    """One episode as T2.8's runner plays it: make before reset, the handle bound to this arm's kind."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    act = load(arm).make(view.observation_space, view.action_space, seed,
                         privileged=lambda: env.privileged(ARMS[arm]))
    obs, _ = view.reset(seed=seed)
    done = False
    while not done:
        obs, reward, _, done, _ = view.step(act(obs))
        assert reward is None
    return env.episode_record(), act.report()


@pytest.mark.parametrize("arm", sorted(ARMS))
def test_each_reference_arm_passes_its_own_static_check_and_only_its_own(arm):
    """env_spec 14.5: these three may name `privileged`; the same source under any other arm's name fails."""
    src = (DIR / f"{arm.replace('-', '_')}.py").read_text()
    assert storegym.check_arm_source(arm, src) == []
    assert storegym.check_arm_source("heuristic", src) != []


def test_the_library_modules_name_no_simulator_internal():
    """The arms' planning code reads the observation and the privileged dict it is handed, nothing else:
    checked as the reference arms' own code is, with `privileged` the only name allowed."""
    for name in ("refmodel", "refdp", "refmip"):
        src = (DIR.parent / f"{name}.py").read_text()
        assert storegym.check_arm_source("oracle", src) == [], name


@pytest.mark.parametrize("regime", ["free", "constrained"])
def test_the_oracles_plan_within_the_regime_so_nothing_is_clipped(regime):
    """The duty of S8: the planners never request a price the regime would clip (prof-or T2.3d r1)."""
    world = K.make_world(n=6, t=20, pricing_regime=regime, q_max=64)
    for arm in ("oracle", "oracle-list", "hindsight"):
        rec, _ = play(arm, world, 3)
        assert not rec["price_clipped"].any(), (arm, regime)
        assert rec["privileged"]
    rec, _ = play("oracle-list", world, 3)
    assert (rec["price_index"] == 5).all()


def test_the_oracles_expected_value_is_its_mean_profit():
    """The oracle's DP value is the exact expected profit of the policy it plays (refdp's docstring), so
    over many seeds the simulator's mean profit agrees with it within sampling error."""
    world = K.make_world(n=2, t=30, w=8, h=8, sku={"shelf_life": [3, 0], "case_pack": [4, 6],
                                                   "log_base": [[1.0, 1.4]] * 38}, d_cap=6, q_max=64)
    world["calendar"] = {"events": [[0, 0]] * 34, "snap": [0] * 34}
    profits, values = [], []
    for seed in range(200):
        rec, rep = play("oracle", world, seed)
        profits.append(rec["reward"].sum())
        values.append(rep["expected_profit"])
    diff = np.array(profits) - np.array(values)
    assert abs(diff.mean()) <= 4 * diff.std(ddof=1) / np.sqrt(len(diff)), (diff.mean(), diff.std())


def test_no_reference_arm_beats_hindsight_on_any_pair():
    world = K.make_world(n=4, t=25, q_max=64)
    for seed in range(3):
        rec, rep = play("hindsight", world, seed)                       # its own played profit too
        assert rec["reward"].sum() <= rep["bound"] + 1e-9, ("hindsight", seed)
        for arm in ("oracle", "oracle-list"):
            rec, _ = play(arm, world, seed)
            assert rec["reward"].sum() <= rep["bound"] + 1e-9, (arm, seed)


def test_a_tight_budget_restricts_the_oracle_and_never_raises_its_value():
    world = K.make_world(n=1, t=30, w=8, h=8, sku={"shelf_life": [5], "case_pack": [2],
                                                   "log_base": [[1.2]] * 38}, d_cap=8, q_max=64)
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    sku = refmodel.skus(obs, env.privileged("model"), q_max=64)[0]
    exact = refdp.solve(sku)
    tight = refdp.plan(sku, budget=exact.states)          # well under the exact work
    assert tight.cap_plan < sku.cap and tight.value0 <= exact.value0 + 1e-9


# ------------------------------------------------------------------ no peeking (D-0146; the lead's T3.3 r1)
# What the oracles may know (protocol 4.5, env_spec 14.4, D-0136): through privileged("model"), the true
# parameters of every day (mean demand at list, elasticity, dispersion, zero share, costs, lead times,
# shelf lives), the day t, the horizon T and the shift. So T2.2's future_perturbed, which moves later
# demand *parameters*, may rightly change their earlier actions, and is not their test. What they may not
# know is the demand actually drawn on any later day: the shocks U. This test changes only those, after
# reset, and requires every observation and action up to day t + 1 to stay as it was. hindsight is not an
# arm: it reads the shocks by definition (privileged("hindsight")), so it is not in this test.
NO_PEEK_WORLD = {"n": 6, "t": 20, "q_max": 64}


def oracle_arm(arm):
    def make_act(view, env):
        return load(arm).make(view.observation_space, view.action_space, 0, privileged=lambda: env.privileged("model"))
    return make_act


def tight_oracle(view, env):
    """The same planner at a budget so small that it cannot plan every SKU exactly (the test asserts
    that some SKU plays another branch)."""
    o = refdp.Oracle(view.action_space, list_only=False, budget=2_000)

    def act(obs):
        return o.act(obs, lambda: env.privileged("model"))
    act.report = o.report
    return act


def episode(make_act, world, seed, t=None):
    """One episode through the arm view. With t, the shocks of every day after t are replaced by 1 - U
    after reset (the realised future changes; no parameter does). Returns the observation and action
    digests of every day, the demand record and the arm's report."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    act = make_act(view, env)
    obs, _ = view.reset(seed=seed)
    if t is not None:
        env._u[world["W"] + t + 1:] = 1.0 - env._u[world["W"] + t + 1:]
    seen, acts, done = [K.digest(obs)], [], False
    while not done:
        a = act(obs)
        acts.append(K.digest(a))
        obs, _, _, done, _ = view.step(a)
        seen.append(K.digest(obs))
    return seen, acts, env.episode_record()["demand"], act.report()


@pytest.mark.parametrize("who", ["oracle", "oracle-list", "tight"])
@pytest.mark.parametrize("seed,t", [(0, 0), (1, 6), (2, 13)])
def test_the_demand_drawn_on_later_days_does_not_reach_an_earlier_oracle_action(who, seed, t):
    world = K.make_world(**NO_PEEK_WORLD)
    make_act = tight_oracle if who == "tight" else oracle_arm(who)
    a_obs, a_act, a_dem, rep = episode(make_act, world, seed)
    b_obs, b_act, b_dem, _ = episode(make_act, world, seed, t)
    assert a_obs[: t + 2] == b_obs[: t + 2], "o_0 .. o_{t+1} come before day t+1's draw"
    assert a_act[: t + 2] == b_act[: t + 2], "an action up to day t+1 moved with the draws of later days"
    assert np.array_equal(a_dem[: t + 1], b_dem[: t + 1]) and not np.array_equal(a_dem[t + 1:], b_dem[t + 1:]), \
        "the change must reach the simulator after day t, and only there"
    if who == "tight":
        assert {s["method"].rsplit("-", 1)[0] for s in rep["skus"]} - {"exact"}, "the tight budget must play other branches"
