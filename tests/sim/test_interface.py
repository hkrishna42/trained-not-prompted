"""D-0148 (5) to (7): readings of the action, the episode's bounds, the training view and the static
check that T2.2 left untested (T2.3b).

Spec: docs/env_spec.md version 1.3.4 (commit 9536045), sections 6, 9, 14.1 and 14.5. test-engineer's
T2.3 review (r1, major 1) found these readings untested: mutants d0148-float-action-accepted,
d0148-step-after-truncation-no-check, d0148-train-view-no-guard-at-step and d0148-no-nfkc each passed
all 246 gating tests (R-20261224-032634-3a8e84).
"""
import ast
import json
import os
import subprocess
import sys

import numpy as np
import pytest
import simkit as K

ACT = {"price": np.full(3, K.LIST, dtype=np.int64), "order": np.ones(3, dtype=np.int64)}


def _fresh_record(world, seed, days):
    """The record of an episode that steps ACT for `days` days from reset(seed), and nothing else."""
    env = K.env_for(world)
    env.reset(seed=seed)
    for _ in range(days):
        env.step(ACT)
    return env.episode_record()


# ------------------------------------------------------------------- D-0148 (5): the action
@pytest.mark.parametrize("bad", [
    {"price": [5.0, 5.0, 5.0], "order": [1, 1, 1]},
    {"price": [5, 5, 5], "order": [1.0, 1.0, 1.0]},
    {"price": [5.5, 5.0, 5.0], "order": [1, 1, 1]},
    {"price": [5, 5, 5], "order": [0.9, 1.0, 1.0]},
])
def test_a_non_integer_action_is_refused_and_the_day_does_not_advance(bad):
    """Section 6, validity, and D-0148 (5): an action needs integer dtype. A float array, whole-valued
    or not, is outside the action space (gymnasium agrees), so step raises ValueError instead of
    truncating 5.5 to 5. The refused step changes nothing: the episode then played is the reference."""
    w = K.make_world(n=3, t=4)
    env = K.env_for(w)
    env.reset(seed=2)
    bad = {k: np.asarray(v) for k, v in bad.items()}
    assert not env.action_space.contains(bad)
    with pytest.raises(ValueError):
        env.step(bad)
    for _ in range(w["T"]):
        env.step(ACT)
    assert K.digest(env.episode_record()) == K.digest(_fresh_record(w, 2, w["T"]))


# ------------------------------------------------------- D-0148 (5): step outside an episode
def test_step_before_reset_raises_runtime_error():
    """Section 9 and D-0148 (5): step outside an episode raises RuntimeError, before any reset."""
    with pytest.raises(RuntimeError):
        K.env_for(K.make_world(n=3)).step(ACT)


def test_step_after_truncation_raises_and_changes_nothing():
    """Section 9 and D-0148 (5): after day T-1 the episode is over. step raises RuntimeError (not an
    IndexError from running off the arrays), through the simulator and through the arm view, and the
    episode record is unchanged."""
    w = K.make_world(n=3, t=4)
    env = K.env_for(w)
    env.reset(seed=1)
    for _ in range(w["T"]):
        env.step(ACT)
    before = K.digest(env.episode_record())
    with pytest.raises(RuntimeError):
        env.step(ACT)
    assert K.digest(env.episode_record()) == before
    view = K.sg().ArmView(env)
    view.reset(seed=1)
    for _ in range(w["T"]):
        view.step(ACT)
    with pytest.raises(RuntimeError):
        view.step(ACT)
    assert K.digest(env.episode_record()) == before


# --------------------------------------------------------- D-0148 (6): the training view's step
def test_a_train_view_never_steps_a_dev_world():
    """14.5 (D-0134) and D-0148 (6): a train view on a dev world refuses at reset, and refuses at
    step too, after the runner has reset the simulator itself, as it does for a dev evaluation. The
    refused step returns no reward and does not advance the day."""
    dev = K.make_world(n=3, t=4, family="dev", world_id="dev-step")
    env = K.env_for(dev)
    view = K.sg().ArmView(env, train=True)
    with pytest.raises(PermissionError):
        view.reset(seed=3)
    env.reset(seed=3)
    with pytest.raises(PermissionError):
        view.step(ACT)
    for _ in range(dev["T"]):
        env.step(ACT)
    assert K.digest(env.episode_record()) == K.digest(_fresh_record(dev, 3, dev["T"]))


@pytest.mark.parametrize("home", ["small", "train"])
def test_a_train_view_refuses_to_step_once_another_view_has_switched_to_a_dev_world(home):
    """D-0148 (6): one simulator, two views, as in a tune run that trains and plays the dev evaluator.
    After the evaluation view resets into a dev world, the train view's next step is refused."""
    w = K.make_world(n=3, t=4, family=home, world_id=f"{home}-shared")
    dev = K.make_world(n=3, t=4, family="dev", world_id="dev-shared", params_seed=7)
    env = K.env_for(w)
    train_view, eval_view = K.sg().ArmView(env, train=True), K.sg().ArmView(env)
    train_view.reset(seed=0)
    assert isinstance(train_view.step(ACT)[1], float)
    eval_view.reset(seed=0, options={"world": dev})
    with pytest.raises(PermissionError):
        train_view.step(ACT)
    assert eval_view.step(ACT)[1] is None


STEP_PROBE = """
import json, sys
import numpy as np
import storegym
out = []
for world in json.loads(sys.argv[1]):
    env = storegym.StoreEnv(world=world)
    env.reset(seed=0)                     # the runner's own reset of its simulator
    act = {"price": np.full(world["N"], 5), "order": np.zeros(world["N"], dtype=np.int64)}
    try:
        storegym.ArmView(env, train=True).step(act)
        out.append("stepped")
    except PermissionError:
        out.append("refused")
    out.append(storegym.ArmView(env).step(act)[1])   # an evaluation view steps it, with no reward
print(json.dumps(out))
"""


@pytest.mark.parametrize("declared,families", [("test", ["test"]), ("shift", ["shift", "variant"])])
def test_a_train_view_never_steps_a_sealed_world(declared, families):
    """D-0148 (6): the step check holds on test, shift and variant worlds, loaded by an official run
    that declares them (each in a fresh process, as in test_seal.py)."""
    worlds = []
    for f in families:
        w = K.make_world(family=f, world_id=f"sealed-{f}", base_world_id="sealed-base")
        if f == "shift":
            w["shift"] = {"factor": "s_c", "value": 3 / 7}
        if f == "variant":
            w["variants"] = [{"param": "P31", "value": 0.40}]
        worlds.append(w)
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND="official", HARNESS_WORLDS=declared)
    out = subprocess.run([sys.executable, "-c", STEP_PROBE, json.dumps(worlds)], env=env, capture_output=True,
                         text=True, check=False, timeout=300)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout.strip().splitlines()[-1]) == ["refused", None] * len(families)


# ------------------------------------------------------ D-0148 (7): the static check and NFKC
def _fullwidth(name):
    """Each ASCII letter and underscore as its full-width form (U+FF41.., U+FF3F). A leading underscore
    stays ASCII: U+FF3F may continue an identifier but not start one."""
    wide = "".join(chr(ord(c) + 0xFEE0) if c.isalpha() or c == "_" else c for c in name)
    return "_" + wide[1:] if name.startswith("_") else wide


def _bold(name):
    """Each lower-case letter as MATHEMATICAL BOLD SMALL (U+1D41A..); underscores stay ASCII."""
    return "".join(chr(0x1D41A + ord(c) - ord("a")) if "a" <= c <= "z" else c for c in name)


LOOKALIKES = [(spell(name), name) for name in ("episode_record", "privileged", "unwrapped", "__globals__", "f_back")
              for spell in (_fullwidth, _bold)]


@pytest.mark.parametrize("spelling,name", LOOKALIKES)
def test_python_reads_a_lookalike_spelling_as_the_name(spelling, name):
    """Why D-0148 (7) normalises: Python NFKC-normalises identifiers, so env.<lookalike> is
    env.<name>. If this ever stops holding, the static check's normalisation is moot, not wrong."""
    assert spelling != name
    assert ast.parse(f"env.{spelling}", mode="eval").body.attr == name


@pytest.mark.parametrize("spelling,name", LOOKALIKES)
def test_static_check_catches_a_lookalike_spelling(spelling, name):
    """14.5 and D-0148 (7): the static check normalises the source as Python does, so a full-width or
    mathematical-bold spelling of a banned name is caught, as an attribute, in getattr and in a
    comment. `privileged` stays allowed for the three reference arms."""
    for arm in ("naive", "ppo", "llm-A", "oracle", "hindsight"):
        allowed = name == "privileged" and arm in ("oracle", "hindsight")
        for src in (f"y = env.{spelling}\n", f'y = getattr(env, "{spelling}")\n', f"# {spelling}\n"):
            found = K.sg().check_arm_source(arm, src)
            assert (found == []) is allowed, (arm, src, found)


def test_static_check_passes_a_lookalike_of_a_longer_identifier():
    """D-0141's negatives after normalisation: a look-alike of a longer identifier is no match."""
    for src in (f"{_fullwidth('episode_records')} = []\n", f"{_bold('privileged_mode')} = 1\n",
                f"my{_fullwidth('unwrapped')}x = 2\n"):
        assert K.sg().check_arm_source("naive", src) == [], src
