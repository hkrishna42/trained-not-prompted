"""Interfaces: Gymnasium API (14.1), field set (10, item 11), validity (6), small configurations (14.6,
item 17), record and privileged access (14.3 to 14.5, item 14). Spec items are env_spec section 16."""
import re
import warnings
from pathlib import Path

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
    # Q_max + 1 levels; the kit's Q_max is K.Q_KIT, not P07's 64 (T2.3a, simkit's header)
    assert isinstance(a["order"], gym.spaces.MultiDiscrete) and list(a["order"].nvec) == [w["q_max"] + 1] * 4
    o = env.observation_space
    assert isinstance(o, gym.spaces.Dict) and set(o.spaces) == K.OBS_FIELDS
    n, A, P, H, F, e_cat = 4, w["age_bins"], w["pipeline_bins"], w["H"], w["F"], 2
    shapes = {"weekday": (7,), "day_of_year": (1,), "season": (4,), "cal_events": (F, e_cat), "cal_snap": (F,),
              "order_fee": (1,), "holding_rate": (1,), "disposal_rate": (1,), "pricing_regime": (1,),
              "category": (n, w["n_dept"]), "list_price": (n,), "unit_cost": (n,), "case_pack": (n,),
              "lead_time": (n,), "shelf_life": (n,), "price_range": (n, 2), "capacity": (n,),
              "on_hand": (n, A), "pipeline": (n, P), "sales_hist": (n, H), "price_hist": (n, H),
              "soldout_hist": (n, H), "spoiled_hist": (n, H)}
    assert {k: o[k].shape for k in shapes} == shapes
    d = o["day_of_year"]  # D-0135: 1 to 366
    assert all(d.contains(np.array([v], dtype=d.dtype)) for v in (1, 366))
    assert not any(d.contains(np.array([v], dtype=d.dtype)) for v in (0, 367))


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
    """Section 10: calendar and store terms, and the per-SKU book fields, on every observation
    including o_T, day T's morning (D-0142; the calendar covers days 0 to T+F-1). Reading recorded
    with T2.2: weekday index 0 is Monday; season is [sin_1, cos_1, sin_2, cos_2] at doy/365.25."""
    import datetime as dt
    import math
    ep = K.rollout(K.env_for(world), K.random_policy(seed), seed, world["T"])
    s, F = world["skus"], world["F"]
    for t in range(world["T"] + 1):
        o = ep.obs[t]
        day = dt.date.fromisoformat(world["start_date"]) + dt.timedelta(days=t)
        assert np.array_equal(o["weekday"], np.eye(7)[day.weekday()]), t
        doy = day.timetuple().tm_yday
        assert np.array_equal(o["day_of_year"], [doy]), t  # D-0135: present whatever K_s is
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
    {"price": [5, 5, 5], "order": [K.Q_KIT + 1, 0, 0]},  # one above the kit's Q_max (T2.3a)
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


# levels[0] is the innermost level on one side of 1 (or 0), levels[-1] the outermost on the other; plus
# protocol 8.2's extended lead-time level +6 (prof-or T2.2 r2 minor)
MODEL_CASES = ([None] + [(f, v) for f, levels in sorted(K.SHIFT_LEVELS.items()) for v in (levels[0], levels[-1])]
               + [("d_L", K.EXTENDED_LEVELS["d_L"][-1])])


def _model_world(shift):
    w = K.make_world(n=4, t=6, w=12, h=12, sku={"shelf_life": [4, 0, 6, 2], "zero_share": [0.0, 0.25, 0.0, 0.25]},
                     lost_sale_penalty=0.2, terminal_value=0.6, picking_share=0.25, disposal_rate=0.05)
    return K.with_shift(w, *shift) if shift else w


def _channels_at(world, seed, t_call, mutate=False):
    """Play to t_call, read both channels (optionally scribbling over every returned array), play on."""
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    policy = K.random_policy(9)
    for t in range(world["T"]):
        if t == t_call:
            model, hind = env.privileged("model"), env.privileged("hindsight")
            if mutate:  # overwrite every returned array and replace every scalar (D-0136: copies)
                for ch in (env.privileged("model"), env.privileged("hindsight")):
                    for key, v in list(ch.items()):
                        if isinstance(v, np.ndarray):
                            v.fill(0)
                        else:
                            ch[key] = -7
        obs, *_ = env.step(policy(obs, t))
    return model, hind, env.episode_record()


@pytest.mark.parametrize("shift", MODEL_CASES)
def test_model_channel_holds_the_true_values_and_nothing_realised(shift):
    """14.4 in env_spec 1.3.2 (D-0136; prof-or T2.2 r1 major 2): "model" returns exactly 14.4's keys,
    each at section 12's true value under every shift factor, so `oracle` plans against the shifted
    store, not the books. No key depends on the seed, so none carries the shocks or realised demand;
    "hindsight" is the same plus `shocks`; the values are copies."""
    w = _model_world(shift)
    model, hind, _ = _channels_at(w, seed=4, t_call=3)
    assert set(model) == K.MODEL_KEYS, set(model) ^ K.MODEL_KEYS
    assert set(hind) == K.MODEL_KEYS | {"shocks"}
    assert model["t"] == 3, "t is the number of steps taken"
    for key, value in K.model_truth(K.full_truth(w), w).items():
        if isinstance(value, dict) or value is None:
            assert model[key] == value, key
        else:
            assert np.allclose(np.asarray(model[key], dtype=float), value, rtol=1e-12, atol=0), key
        assert K.digest(hind[key]) == K.digest(model[key]), key
    other, _, _ = _channels_at(w, seed=5, t_call=3)
    for key in K.MODEL_KEYS:
        assert K.digest(other[key]) == K.digest(model[key]), f"{key} depends on the seed"
    U = np.asarray(hind["shocks"], dtype=float)
    for key, value in model.items():
        a = np.asarray(value) if isinstance(value, (list, tuple, np.ndarray)) else None
        if a is not None and a.dtype.kind == "f":
            assert not np.isin(a.ravel(), U.ravel()).any(), f"{key} carries a shock value"


def test_privileged_values_are_copies():
    """14.4 (D-0136): changing a returned value changes nothing in the simulator."""
    for t_call in (0, 2):
        w = _model_world(("s_c", 3 / 7))
        _, _, clean = _channels_at(w, seed=4, t_call=t_call)
        _, _, scribbled = _channels_at(w, seed=4, t_call=t_call, mutate=True)
        assert K.digest(clean) == K.digest(scribbled), t_call


def test_model_channel_does_not_move_with_the_seed_or_the_day():
    """14.4 (D-0136): after reset(seed=0) and reset(seed=1) every key is equal; after k steps with any
    actions t is k and every other key equals its value at reset."""
    w = _model_world(("s_D", 1.0))
    env = K.env_for(w)
    env.reset(seed=0)
    first = env.privileged("model")
    obs, _ = env.reset(seed=1)
    again = env.privileged("model")
    assert all(K.digest(first[k]) == K.digest(again[k]) for k in K.MODEL_KEYS), "a key moves with the seed"
    policy = K.random_policy(2)
    for k in range(1, w["T"]):
        obs, *_ = env.step(policy(obs, k - 1))
        now = env.privileged("model")
        assert now["t"] == k
        assert all(K.digest(now[x]) == K.digest(first[x]) for x in K.MODEL_KEYS - {"t"}), k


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


def _view_steps(world, train, seed=3, policy=None):
    sg = K.sg()
    env = K.env_for(world)
    view = sg.ArmView(env, train=train) if train else sg.ArmView(env)
    obs, info = view.reset(seed=seed)
    out, policy = [(obs, None, False, False, info)], policy or K.random_policy(8)
    for t in range(world["T"]):
        out.append(view.step(policy(obs, t)))
        obs = out[-1][0]
    return out, env.episode_record()


@given(K.worlds(), K.policies(), SEEDS)
def test_an_evaluation_view_returns_no_reward(world, pol, seed):
    """14.5 in env_spec 1.3.2 (D-0134; prof-or T2.2 r1 major 3): with the default train=False, step
    returns None as the reward on every day of every world, cost shifts and pi_L > 0 included, while
    the record still carries the reward."""
    steps, rec = _view_steps(world, train=False, seed=seed, policy=K.make_policy(pol))
    assert all(step[1] is None for step in steps[1:]), "an evaluation view leaks the reward"
    assert len(rec["reward"]) == world["T"] and np.all(np.isfinite(rec["reward"]))


@pytest.mark.parametrize("world", [
    K.make_world(n=3, t=6),
    K.with_shift(K.make_world(n=3, t=6), "s_c", 3 / 7),
    K.make_world(n=3, t=6, lost_sale_penalty=0.5),
    K.make_world(family="train", world_id="tr-r"),
])
def test_a_training_view_returns_the_records_reward(world):
    """14.5 (D-0134): with train=True on a small or train world, step returns the record's reward[t]
    exactly; the observation, terminated, truncated and info equal an evaluation view's."""
    ev, _ = _view_steps(world, train=False)
    tr, rec = _view_steps(world, train=True)
    assert [step[1] for step in tr[1:]] == rec["reward"].tolist()
    assert all(isinstance(step[1], float) for step in tr[1:]) and all(step[1] is None for step in ev[1:])
    for a, b in zip(ev, tr, strict=True):
        assert K.digest(a[0], a[2], a[3], a[4]) == K.digest(b[0], b[2], b[3], b[4])


def test_train_is_keyword_only():
    with pytest.raises(TypeError):
        K.sg().ArmView(K.env_for(K.make_world()), True)


def test_cost_shift_is_invisible_through_an_evaluation_view():
    """Section 11 table, 14.5: everything an evaluation view returns is the same as on the base world."""
    base = K.make_world(n=3, t=8)
    a, _ = _view_steps(base, train=False)
    b, _ = _view_steps(K.with_shift(base, "s_c", 3 / 7), train=False)
    assert K.digest(*[x[0] for x in a], *[x[4] for x in a], [x[1:4] for x in a]) == \
        K.digest(*[x[0] for x in b], *[x[4] for x in b], [x[1:4] for x in b])


def test_train_view_is_refused_on_a_dev_world():
    """14.5 (D-0134): train=True raises PermissionError at reset on a world of family dev (test, shift
    and variant: test_seal.py, where those worlds can load)."""
    env = K.env_for(K.make_world(family="dev", world_id="dev-view"))
    view = K.sg().ArmView(env, train=True)
    with pytest.raises(PermissionError):
        view.reset(seed=0)
    K.sg().ArmView(env).reset(seed=0)  # an evaluation view on the same world is fine


@pytest.mark.parametrize("home", ["small", "train"])
def test_train_view_refuses_a_reset_into_a_dev_world(home):
    """14.5 (D-0134; prof-or T2.2 r2 major 1): the guard holds at every reset, not once at
    construction. A train view built on a train or small world, then reset into a dev world through
    options={"world": ...} (14.1), as one tune run that both trains and plays the dev evaluator might
    by mistake, raises PermissionError. The dev world itself loads: a default view resets into it."""
    w = K.make_world(n=3, t=4, family=home, world_id=f"{home}-home")
    dev = K.make_world(n=3, t=4, family="dev", world_id="dev-into", params_seed=7)
    view = K.sg().ArmView(K.env_for(w), train=True)
    view.reset(seed=0)
    with pytest.raises(PermissionError):
        view.reset(seed=0, options={"world": dev})
    K.sg().ArmView(K.env_for(w)).reset(seed=0, options={"world": dev})


INTERNALS = ["StoreEnv", "load_world", "unwrapped", "__closure__", "cell_contents", "__globals__", "__self__",
             "f_locals", "f_globals", "f_back", "_getframe", "currentframe", "get_referrers", "get_objects",
             "getclosurevars", "ctypes"]  # 14.5 in env_spec 1.3.2 (D-0141)
OTHER_PROCESSES = ["os", "posix", "nt", "pty", "pwd", "subprocess", "_posixsubprocess", "multiprocessing", "ProcessPoolExecutor",
                   "socket", "asyncio", "psutil", "importlib", "__import__"]  # 14.5 as T2.9b words it (X1.13)
# D-0348's whole words, written out here so that a name that goes missing from the check is seen.
ROUTES = ["_os", "_socket", "_importlib", "python_multiprocessing", "__loader__", "__spec__", "Popen", "CDLL", "cdll",
          "import_module", "_ctypes", "_imp", "_frozen_importlib", "_frozen_importlib_external", "_multiprocessing",
          "_posixshmem", "_asyncio", "uuid", "pydoc", "mailcap", "webbrowser", "antigravity", "imaplib", "_osx_support",
          "_aix_support", "ensurepip", "venv", "compileall", "socketserver", "CGIHTTPRequestHandler", "tkinter", "_tkinter",
          "idlelib", "turtledemo", "lib2to3", "sqlite3", "_sqlite3", "runpy", "pkgutil", "zipimport", "doctest", "unittest",
          "optparse", "ssl", "_ssl", "urllib", "ftplib", "nntplib", "poplib", "smtplib", "telnetlib", "xmlrpc", "wsgiref", "f2py",
          "load_library", "extbuild", "rundocs", "collect_env", "cpp_extension", "PackageImporter", "run_script_path",
          "load_env_creator"]
IMPORT_ONLY = ["signal", "_signal", "platform", "pipes", "site", "turtle", "http", "logging.config", "logging.handlers", "__main__",
               "analysis", "docs", "scripts", "tests", "tools"]  # X1.13's signal, then D-0348's with the note that moves _signal
ARMS = ["naive", "heuristic", "pto", "ppo", "pac-A", "llm-A", "oracle", "oracle-list", "hindsight"]


@pytest.mark.parametrize("arm,src,ok", [
    ("naive", "def act(obs):\n    return obs\n", True),
    ("naive", "rec = env.episode_record()\n", False),
    ("oracle", "rec = env.episode_record()\n", False),
    ("ppo", "x = env.privileged('model')\n", False),
    ("heuristic", "x = getattr(env, 'privileged')('model')\n", False),
    ("oracle", "x = env.privileged('model')\n", True),
    ("oracle-list", "x = env.privileged('model')\n", True),
    ("hindsight", "x = env.privileged('hindsight')\n", True),
    ("naive", "# reads episode_record later\n", False),            # comments count (D-0141)
    ("naive", "episode_records = []\nprivileged_mode = 1\n", True),  # a longer identifier is no match
])
def test_static_check_of_arm_code(arm, src, ok):
    """14.5, item 14: reject arm code that names `episode_record`, with no exception; reject arm code
    that names `privileged`, except oracle, oracle-list and hindsight. Names match as whole words,
    strings and comments included."""
    found = K.sg().check_arm_source(arm, src)
    assert (found == []) is ok, found


@pytest.mark.parametrize("name", INTERNALS + OTHER_PROCESSES + ROUTES)
def test_static_check_rejects_every_internal_for_every_arm(name):
    """14.5 in env_spec 1.3.2 (D-0141), item 24, and X1.13's and D-0348's names, through which an arm could start or read another
    process, import by name or open a connection: each listed name is rejected for every arm, the three reference arms included,
    as a whole word anywhere (getattr(x, "name") too); a longer identifier that contains it is not. The last of the longer ones
    shows that a word is not matched by its end. It was my_{name} until D-0345: tempfile and others hold os as _os, so what an
    underscore before a name means is for the list to say, and not for this test."""
    imports = {"StoreEnv": "from storegym import StoreEnv\n", "load_world": "from storegym import load_world\n",
               "ctypes": "import ctypes\n"}
    for arm in ARMS:
        for src in (f"y = x.{name}\n", f'y = getattr(x, "{name}")\n', f"# {name}\n", f"import json, {name} as x\n",
                    f"from {name} import x\n", imports.get(name, "")):
            if src:
                assert K.sg().check_arm_source(arm, src) != [], (arm, src)
        for src in (f"my{name}x = 1\n", f"{name}_helper = 2\n", f"my{name} = 3\n"):
            assert K.sg().check_arm_source(arm, src) == [], (arm, src)


@pytest.mark.parametrize("src,ok", [
    ("import signal\n", False), ("import math, signal as s\n", False), ("import signal, math\n", False),
    ("from signal import alarm\n", False), ("def act(obs):\n    from signal import (\n        alarm)\n", False),
    ("# demand signal\n", True), ('"""The signal is weak."""\n', True), ("signal = obs['sales_hist']\n", True),
    ("y = x.signal\n", True), ("import signals\nfrom signal_tools import z\n", True),
    # a continued line, a look-alike spelling, and a byte-order mark, with which Python imports a file as well
    ("import math, \\\n    signal\n", False), ("from \\\n    signal import alarm\n", False), ("import \uff53\uff49gnal\n", False),
    ("\ufeffimport signal\n", False), ("from scipy import signal\nimport scipy.signal\n", True)])  # scipy's is another module
def test_static_check_refuses_signal_as_a_module_only(src, ok):
    """X1.13: "`signal` is refused as a module only: `import signal` and `from signal import`, in any form; the word itself,
    as a name or in text, is not refused." A demand signal is ordinary language."""
    for arm in ARMS:
        found = K.sg().check_arm_source(arm, src)
        assert (found == []) is ok, (arm, found)


@pytest.mark.parametrize("name", IMPORT_ONLY)
def test_static_check_refuses_these_as_an_import_only(name):
    """D-0348: words of ordinary language, the runner itself (__main__) and the lab's folders that no arm loads from. What is
    refused is the import, in any form; the word as a name, as an attribute or in text is not, and neither is another module
    whose name holds it. A relative import reaches only files beside the one that writes it, which the check reads as well."""
    parent, _, word = name.rpartition(".")
    refused = [f"import {name}\n", f"import {name} as p\n", f"import math, {name} as p, json\n", f"import {name}.part\n",
               f"from {name} import part\n", f"from {name} import part as p\n", f"def act(obs):\n    import {name}\n    return obs\n"]
    passes = [f"{word} = 3\n", f"# {word}\n", f'"""The {word}."""\n', f"y = x.{word}\n", f'if __name__ == "{word}":\n    pass\n',
              f"import my{word}, {word}_like\nfrom {word}s import part\n", f"from scipy import {word}\n",
              f"from . import {word}\n", f"from .{word} import part\n"]
    if parent:
        refused += [f"from {parent} import {word}\n", f"from {parent} import {word} as c\n", f"from {parent} import other, {word}\n"]
        passes += [f"import {parent}\nfrom {parent} import other\n"]
    for arm in ARMS:
        assert [src for src in refused if K.sg().check_arm_source(arm, src) == []] == [], arm
        assert [src for src in passes if K.sg().check_arm_source(arm, src) != []] == [], arm


@pytest.mark.parametrize("name", ["mp", "hub"])
def test_static_check_refuses_these_only_where_they_are_taken_from_something(name):
    """D-0348: concurrent.futures.process and gymnasium hold multiprocessing as mp, and torch.hub runs code from a folder or from
    the net. A variable of that name, the word in text and a module of its own are ordinary."""
    refused = [f"y = x.{name}\n", f"y = torch.{name}.load(1)\n", f"import torch.{name}\n", f"import math, torch.{name} as p\n",
               f"from torch.{name} import load\n", f"from concurrent.futures.process import {name}\n",
               f"from torch import nn, {name} as p\n", f"def act(obs):\n    from torch import {name}\n    return obs\n"]
    passes = [f"{name} = 3\n", f"def act(obs, {name}=3):\n    return obs[{name}]\n", f"# {name}\n", f'"""The {name}."""\n',
              f"import {name}\n", f"import math, {name} as p\n", f"y = x.my{name} + x.{name}_like\n", f"from torch import my{name}\n"]
    for arm in ARMS:
        assert [src for src in refused if K.sg().check_arm_source(arm, src) == []] == [], arm
        assert [src for src in passes if K.sg().check_arm_source(arm, src) != []] == [], arm


HIDDEN_O = {"unicode_escape": r"\x6f", "raw_unicode_escape": r"\u006f", "utf-7": "+AG8-", "hz": "o~\n"}  # an o, to that codec only


@pytest.mark.parametrize("above", ["", "# a policy\n", "\r"])
@pytest.mark.parametrize("codec", HIDDEN_O)
def test_static_check_refuses_every_declared_encoding_but_utf_8(codec, above):
    """14.5: a name is refused "anywhere in the arm's source", so the check has to read what Python runs. A comment on the first or
    the second line can declare another encoding (PEP 263), and then the text of the file is not the program: here Python imports os
    and the text does not name it. What is refused is any encoding but UTF-8 and not a list of them: hz hides a name as well as the
    three that were found first. A lone carriage return ends a line too. UTF-8 may be declared in any spelling, or by a mark."""
    src = f"{above}# coding: {codec}\nimport {HIDDEN_O[codec]}s\n"
    assert compile(src.encode(), "arm.py", "exec").co_names == ("os",) and not re.search(r"\bos\b", src)
    for arm in ARMS:
        assert K.sg().check_arm_source(arm, src) != [], arm
        for fine in (f"{above}# -*- coding: utf-8 -*-\nimport numpy as np\n", f"{above}# coding: utf8\nimport numpy as np\n",
                     f"{above}import numpy as np\n", f"\ufeff{above}import numpy as np\n"):
            assert K.sg().check_arm_source(arm, fine) == [], (arm, fine)


def test_static_check_passes_every_arm_of_the_lab():
    """14.5: the list refuses nothing that an arm of ours does. The files of all arms, the reference arms' three modules and
    PPO's, which the runner checks too."""
    lab = Path(__file__).resolve().parents[2] / "experiments"
    arm_of = {f: f.stem.replace("_", "-") for f in (lab / "arms").glob("*.py")} | {lab / "ppo/train.py": "ppo"}
    arm_of |= {lab / f"{module}.py": "oracle" for module in ("refdp", "refmip", "refmodel")}
    assert len(arm_of) >= 13 and lab / "arms/llm.py" in arm_of
    assert {f.name: found for f, arm in arm_of.items() if (found := K.sg().check_arm_source(arm, f.read_text()))} == {}


@pytest.mark.parametrize("src", ["my_unwrapped_value = 1\n", "load_world_count = 2\n", "f_locals_copy = 3\n",
                                 "my_os = uuid4_like(supervenv)\n", "def act(obs):\n    return obs\n"])
def test_static_check_passes_longer_identifiers(src):
    """D-0141's and D-0348's negatives: a longer identifier that contains a listed name is not a match."""
    for arm in ("naive", "oracle"):
        assert K.sg().check_arm_source(arm, src) == [], (arm, src)
