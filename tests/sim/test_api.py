"""Interfaces: Gymnasium API (14.1), field set (10, item 11), validity (6), small configurations (14.6,
item 17), record and privileged access (14.3 to 14.5, item 14). Spec items are env_spec section 16."""
import warnings

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)


def _step_through(env, policy, T, seed=0):
    obs, _ = env.reset(seed=seed)
    for t in range(T):
        obs, *_ = env.step(policy(obs, t))
    return obs


def test_check_env_passes_without_warnings():
    """14.1, item 18: gymnasium's checker passes. A checker warning counts as not passing; render is
    skipped because the spec defines no render mode (the text wrapper is separate, 14.2)."""
    from gymnasium.utils.env_checker import check_env
    for world in (K.make_world(), K.make_world(season_k=0), K.make_world(n=1, t=5, season_k=2)):
        env = K.env_for(world)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            check_env(env, skip_render_check=True)
        gym_warnings = [str(w.message) for w in caught if "gymnasium" in w.filename]
        assert gym_warnings == [], gym_warnings


def test_spaces_match_the_spec():
    import gymnasium as gym
    w = K.make_world(n=4, f=3, season_k=2)
    env = K.env_for(w)
    assert isinstance(env, gym.Env)
    a = env.action_space
    assert isinstance(a, gym.spaces.Dict) and set(a.spaces) == {"price", "order"}
    assert isinstance(a["price"], gym.spaces.MultiDiscrete) and list(a["price"].nvec) == [8] * 4
    assert isinstance(a["order"], gym.spaces.MultiDiscrete) and list(a["order"].nvec) == [65] * 4
    o = env.observation_space
    assert isinstance(o, gym.spaces.Dict) and set(o.spaces) == K.OBS_FIELDS
    n, A, P, H, F, e_cat = 4, w["age_bins"], w["pipeline_bins"], w["H"], w["F"], 2
    shapes = {"weekday": (7,), "season": (4,), "cal_events": (F, e_cat), "cal_snap": (F,),
              "order_fee": (1,), "holding_rate": (1,), "disposal_rate": (1,), "pricing_regime": (1,),
              "category": (n, w["n_dept"]), "list_price": (n,), "unit_cost": (n,), "case_pack": (n,),
              "lead_time": (n,), "shelf_life": (n,), "price_range": (n, 2), "capacity": (n,),
              "on_hand": (n, A), "pipeline": (n, P), "sales_hist": (n, H), "price_hist": (n, H),
              "soldout_hist": (n, H), "spoiled_hist": (n, H)}
    assert {k: o[k].shape for k in shapes} == shapes


def test_season_is_empty_when_k_s_is_zero():
    """Section 10: `season` is empty if K_s = 0 (D-0051)."""
    env = K.env_for(K.make_world(season_k=0))
    obs, _ = env.reset(seed=0)
    assert np.asarray(obs["season"]).shape == (0,)


@given(K.worlds(), K.policies(), st.integers(0, 2**31))
def test_observation_field_set_and_space_membership(world, pol, seed):
    """Item 11: the observation's fields are exactly section 10's, every day, and inside the space;
    `info` holds only the two clip flags, N booleans each."""
    env = K.env_for(world)
    ep = K.rollout(env, K.make_policy(pol), seed, world["T"])
    for t, obs in enumerate(ep.obs):
        assert set(obs) == K.OBS_FIELDS, t
        assert env.observation_space.contains(obs), t
    assert set(ep.infos[0]) <= K.INFO_FIELDS
    assert all(not np.any(v) for v in ep.infos[0].values()), "reset: nothing was clipped"
    for info in ep.infos[1:]:
        assert set(info) == K.INFO_FIELDS
        for v in info.values():
            v = np.asarray(v)
            assert v.shape == (world["N"],) and v.dtype == bool


@given(K.worlds(), SEEDS)
def test_observation_contents_match_section_10(world, seed):
    """Section 10: calendar and store terms, and the per-SKU book fields. Reading recorded with
    T2.2: weekday index 0 is Monday; season is [sin_1, cos_1, sin_2, cos_2] at doy/365.25."""
    import datetime as dt
    import math
    ep = K.rollout(K.env_for(world), K.random_policy(seed), seed, world["T"])
    s, F = world["skus"], world["F"]
    for t in range(world["T"]):
        o = ep.obs[t]
        day = dt.date.fromisoformat(world["start_date"]) + dt.timedelta(days=t)
        assert np.array_equal(o["weekday"], np.eye(7)[day.weekday()]), t
        doy = day.timetuple().tm_yday
        season = [f(2 * math.pi * k * doy / 365.25) for k in range(1, world["season_k"] + 1)
                  for f in (math.sin, math.cos)]
        assert np.allclose(o["season"], season, atol=1e-12), t
        assert np.array_equal(o["cal_events"], np.asarray(world["calendar"]["events"])[t:t + F]), t
        assert np.array_equal(o["cal_snap"], np.asarray(world["calendar"]["snap"])[t:t + F]), t
        assert np.allclose(o["order_fee"], [world["order_fee"]])
        assert np.allclose(o["holding_rate"], [world["holding_rate"]])
        assert np.allclose(o["disposal_rate"], [world["disposal_rate"]])
        assert np.array_equal(o["pricing_regime"], [int(world["pricing_regime"] == "constrained")])
        assert np.array_equal(o["category"], np.eye(world["n_dept"])[s["dept"]])
        for name in ("list_price", "unit_cost", "case_pack", "lead_time", "shelf_life", "price_range"):
            assert np.allclose(o[name], s[name], atol=1e-12), (t, name)



def test_reset_options_world_switches_world():
    """14.1: reset(seed, options={"world": w}). Same shapes, new world; options without "world"
    keep the current one (gymnasium's checker passes options={})."""
    w1 = K.make_world(params_seed=1)
    w2 = K.make_world(params_seed=2)
    env = K.env_for(w1)
    a = K.rollout(env, K.const_policy(K.LIST, 1), 0, w1["T"], options={"world": w2})
    b = K.rollout(K.env_for(w2), K.const_policy(K.LIST, 1), 0, w2["T"])
    assert K.episode_digest(a) == K.episode_digest(b)
    c = K.rollout(env, K.const_policy(K.LIST, 1), 0, w2["T"], options={})
    assert K.episode_digest(c) == K.episode_digest(b)


def test_reset_to_a_world_of_other_shapes_is_refused():
    env = K.env_for(K.make_world(n=3))
    with pytest.raises(ValueError):
        env.reset(seed=0, options={"world": K.make_world(n=4)})


@pytest.mark.parametrize("bad", [
    {"price": [8, 5, 5], "order": [0, 0, 0]},
    {"price": [-1, 5, 5], "order": [0, 0, 0]},
    {"price": [5, 5, 5], "order": [-1, 0, 0]},
    {"price": [5, 5, 5], "order": [65, 0, 0]},
    {"price": [5, 5], "order": [0, 0]},
    {"price": [5, 5, 5]},
])
def test_action_outside_the_space_raises(bad):
    """Section 6, validity: outside the action space is a programming error and `step` raises."""
    env = K.env_for(K.make_world(n=3))
    env.reset(seed=0)
    with pytest.raises(ValueError):
        env.step({k: np.asarray(v, dtype=np.int64) for k, v in bad.items()})


def test_small_configuration_n1_t5_runs():
    """Item 17: N = 1 and T = 5 run (T3.3's brute-force checks)."""
    w = K.make_world(n=1, t=5, w=4, h=4, f=1)
    ep = K.rollout(K.env_for(w), K.random_policy(3), 0, 5)
    assert np.asarray(ep.record["sales"]).shape == (5, 1)


def test_one_day_episode_truncates_on_first_step():
    w = K.make_world(n=2, t=1)
    ep = K.rollout(K.env_for(w), K.naive_policy(), 0, 1)
    assert np.asarray(ep.record["reward"]).shape == (1,)


def test_episode_record_raises_before_truncation():
    """14.3, item 14."""
    w = K.make_world(t=3)
    env = K.env_for(w)
    with pytest.raises(RuntimeError):
        env.episode_record()
    obs, _ = env.reset(seed=0)
    with pytest.raises(RuntimeError):
        env.episode_record()
    env.step(K.const_policy(K.LIST)(obs, 0))
    with pytest.raises(RuntimeError):
        env.episode_record()
    env.step(K.const_policy(K.LIST)(obs, 1))
    env.step(K.const_policy(K.LIST)(obs, 2))
    assert "sales" in env.episode_record()


def test_record_carries_identity_and_per_sku_fields():
    """14.3: seed, privileged flag, family, base world, shift; source and draw r per SKU."""
    w = K.make_world(n=3, sku={"source": ["data", "weak", "edge_inelastic"], "draw_r": [0.9, 1.1, 1.0]})
    rec = K.rollout(K.env_for(w), K.naive_policy(), 17, w["T"]).record
    assert int(rec["seed"]) == 17
    assert bool(rec["privileged"]) is False
    assert rec["world_family"] == "small" and rec["world_id"] == w["world_id"]
    assert rec["base_world_id"] is None and rec["shift"] is None and list(rec["variants"]) == []
    assert list(rec["source"]) == ["data", "weak", "edge_inelastic"]
    assert np.allclose(rec["draw_r"], [0.9, 1.1, 1.0])


@pytest.mark.parametrize("kind", ["model", "hindsight"])
def test_privileged_marks_the_record(kind):
    """14.4: a call marks the episode as privileged in its record."""
    w = K.make_world()
    env = K.env_for(w)
    _step_through(env, K.const_policy(K.LIST), w["T"])
    assert bool(env.episode_record()["privileged"]) is False
    obs, _ = env.reset(seed=0)
    env.privileged(kind)  # called mid-episode, after reset; the mark must reach the record
    policy = K.const_policy(K.LIST)
    for t in range(w["T"]):
        obs, *_ = env.step(policy(obs, t))
    assert bool(env.episode_record()["privileged"]) is True
    _step_through(env, policy, w["T"])
    assert bool(env.episode_record()["privileged"]) is False, "the mark belongs to one episode"


def test_privileged_contents():
    """14.4: "model" gives true parameters plus t and T, not the shocks; "hindsight" adds the shock
    array U, (W+T) x N, uniform on (0, 1)."""
    w = K.make_world()
    env = K.env_for(w)
    env.reset(seed=0)
    model = env.privileged("model")
    hind = env.privileged("hindsight")
    assert model["t"] == 0 and model["T"] == w["T"]
    assert "shocks" not in model
    u = np.asarray(hind["shocks"])
    assert u.shape == (w["W"] + w["T"], w["N"])
    assert np.all((u > 0) & (u < 1))
    with pytest.raises(ValueError):
        env.privileged("other")


MODEL_CASES = [None] + [(f, v) for f, levels in sorted(K.SHIFT_LEVELS.items()) for v in (levels[0], levels[-1])]


@pytest.mark.parametrize("shift", MODEL_CASES)
def test_model_channel_holds_the_true_values_and_nothing_realised(shift):
    """14.4 (prof-or T2.2 r1 major 2): "model" gives every true parameter, any shift factor, t and T,
    and not the shocks. Its values are section 12's true values for each shift factor, so `oracle`
    plans against the shifted store, not the books. No value carries a shock or realised demand,
    under any key; "hindsight" holds the same plus the shocks. Keys: simkit.MODEL_KEYS (pinned by T2.2 round 2)."""
    w = K.make_world(n=4, t=6, sku={"shelf_life": [4, 0, 6, 2], "zero_share": [0.0, 0.25, 0.0, 0.25]},
                     lost_sale_penalty=0.2, terminal_value=0.6, picking_share=0.25, disposal_rate=0.05)
    if shift:
        w = K.with_shift(w, *shift)
    env = K.env_for(w)
    obs, _ = env.reset(seed=4)
    policy = K.random_policy(9)
    for t in range(3):
        obs, *_ = env.step(policy(obs, t))
    model, hind = env.privileged("model"), env.privileged("hindsight")
    for t in range(3, w["T"]):
        obs, *_ = env.step(policy(obs, t))
    rec = env.episode_record()
    U = np.asarray(hind["shocks"], dtype=float)
    assert set(model) >= K.MODEL_KEYS, K.MODEL_KEYS - set(model)
    assert "shocks" not in model and set(hind) == set(model) | {"shocks"}
    assert model["t"] == 3 and model["T"] == w["T"]
    for key, value in K.model_truth(K.full_truth(w), w).items():
        if isinstance(value, dict) or value is None:
            assert model[key] == value, key
        else:
            assert np.allclose(np.asarray(model[key], dtype=float), value, rtol=1e-12, atol=0), key
    for key, value in model.items():
        if isinstance(value, (list, tuple, np.ndarray)):
            a = np.asarray(value)
            if a.dtype.kind == "f":
                assert not np.isin(a.ravel(), U.ravel()).any(), f"{key} carries a shock value"
            for days in range(1, w["T"] + 1):
                assert not np.array_equal(a, rec["demand"][:days]), f"{key} carries realised demand"
    for key in K.MODEL_KEYS - {"t"}:
        assert K.digest(hind[key]) == K.digest(model[key]), key


def test_arm_view_exposes_no_path_to_the_simulator():
    """14.5, item 14: the arm view has reset and step, and no attribute leading to the simulator,
    episode_record or privileged. Python cannot make this airtight (14.5); this checks attributes."""
    sg = K.sg()
    w = K.make_world()
    env = K.env_for(w)
    view = sg.ArmView(env)
    assert callable(view.reset) and callable(view.step)
    for name in ("episode_record", "privileged"):
        assert not hasattr(view, name)
    for name in dir(view):
        value = getattr(view, name, None)
        assert value is not env, name
        assert not hasattr(value, "episode_record") and not hasattr(value, "privileged"), name
    for value in getattr(view, "__dict__", {}).values():
        assert value is not env
    last_v = _step_through(view, K.naive_policy(), w["T"], seed=5)
    last_e = _step_through(K.env_for(w), K.naive_policy(), w["T"], seed=5)
    assert K.digest(last_v) == K.digest(last_e), "the view plays the same episode as the simulator"


@pytest.mark.parametrize("arm,src,ok", [
    ("naive", "def act(obs):\n    return obs\n", True),
    ("naive", "rec = env.episode_record()\n", False),
    ("oracle", "rec = env.episode_record()\n", False),
    ("ppo", "x = env.privileged('model')\n", False),
    ("heuristic", "x = getattr(env, 'privileged')('model')\n", False),
    ("oracle", "x = env.privileged('model')\n", True),
    ("oracle-list", "x = env.privileged('model')\n", True),
    ("hindsight", "x = env.privileged('hindsight')\n", True),
])
def test_static_check_of_arm_code(arm, src, ok):
    """14.5, item 14: reject arm code that names `episode_record`, with no exception; reject arm code
    that names `privileged`, except oracle, oracle-list and hindsight."""
    found = K.sg().check_arm_source(arm, src)
    assert (found == []) is ok, found
