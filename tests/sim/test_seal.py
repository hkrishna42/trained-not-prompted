"""The seal (14.7, item 16; protocol 4.1 control 1, 10.10). Each case runs in a fresh process whose
HARNESS_RUN_KIND and HARNESS_WORLDS are set before storegym is imported, as the runner sets them.

The loader reads the world's `family`. A refusal raises PermissionError naming both families."""
import json
import os
import subprocess
import sys

import pytest
import simkit as K

KINDS = ["smoke", "dev", "tune", "official", "analysis"]
DECLARED = ["train", "dev", "test", "shift", None]  # None: --worlds omitted (the harness sets "")
FAMILIES = ["train", "dev", "test", "shift", "variant", "small"]

PROBE = """
import json, os, sys
import storegym
worlds = json.loads(sys.argv[1])
for k, v in json.loads(sys.argv[2]).items():   # what the process does after import
    os.environ[k] = v
out = []
for world in worlds:
    try:
        storegym.load_world(world)
        out.append({"loaded": True})
    except PermissionError as e:
        out.append({"loaded": False, "message": str(e)})
print(json.dumps(out))
"""


def _world(family):
    w = K.make_world(family=family, world_id=f"seal-{family}")
    if family == "shift":
        w["shift"] = {"factor": "s_c", "value": 3 / 7}
        w["base_world_id"] = "seal-test"
    if family == "variant":
        w["variants"] = [{"param": "P31", "value": 0.40}]
        w["base_world_id"] = "seal-test"
    return w


def _probe_many(worlds, kind, declared, after_import=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    if kind is not None:
        env["HARNESS_RUN_KIND"] = kind
    if declared is not None or kind is not None:
        env["HARNESS_WORLDS"] = declared or ""
    out = subprocess.run([sys.executable, "-c", PROBE, json.dumps(worlds), json.dumps(after_import or {})],
                         env=env, capture_output=True, text=True, check=False, timeout=300)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout.strip().splitlines()[-1])


def _probe(family, kind, declared, after_import=None, world=None):
    return _probe_many([world or _world(family)], kind, declared, after_import)[0]


def allowed(family, kind, declared):
    """14.7's table. A run declared `test` or `shift` that is not official matches no row, so it is
    served nothing ("a loaded world matches a declaration when the table below permits it")."""
    if declared in ("train", "dev", None):
        return family in ("train", "dev", "small")
    if kind != "official":
        return False
    return family == "test" if declared == "test" else family in ("shift", "variant")


@pytest.mark.parametrize("kind,declared", [(k, d) for k in KINDS for d in DECLARED])
def test_loader_follows_the_seal_table(kind, declared):
    got = _probe_many([_world(f) for f in FAMILIES], kind, declared)
    for family, g in zip(FAMILIES, got, strict=True):
        assert g["loaded"] is allowed(family, kind, declared), (family, g)
        if not g["loaded"]:
            assert family in g["message"] and (declared or "none") in g["message"], g["message"]


@pytest.mark.parametrize("family", ["test", "shift", "variant"])
def test_a_scratch_run_outside_the_harness_cannot_load_sealed_worlds(family):
    """Protocol 4.1: no HARNESS_* variable at all (a run outside ./h run exec)."""
    assert _probe(family, None, None)["loaded"] is False


@pytest.mark.parametrize("family", ["train", "dev", "small"])
def test_a_scratch_run_can_load_train_dev_and_small_worlds(family):
    assert _probe(family, None, None)["loaded"] is True


@pytest.mark.parametrize("family,kind,declared", [("test", "official", "test"), ("shift", "official", "shift")])
def test_the_process_cannot_change_what_the_loader_reads(family, kind, declared):
    """Protocol 4.1: the arm cannot change the variables the loader reads. A process that sets them
    after importing storegym does not open the seal; one that unsets them does not close it."""
    opened = _probe(family, "smoke", "dev", after_import={"HARNESS_RUN_KIND": kind, "HARNESS_WORLDS": declared})
    assert opened["loaded"] is False
    kept = _probe(family, kind, declared, after_import={"HARNESS_RUN_KIND": "smoke", "HARNESS_WORLDS": ""})
    assert kept["loaded"] is True


def test_shifted_train_world_loads_under_train_and_records_its_factor():
    """14.7, D-0082: a shifted train or dev world keeps its base family and records its factor."""
    w = K.with_shift(K.make_world(family="train", world_id="tr-1", base_world_id="tr-1"), "s_b", 3.0)
    assert _probe(None, "dev", "train", world=w)["loaded"] is True
    rec = K.rollout(K.env_for(w), K.naive_policy(), 0, w["T"]).record
    assert rec["world_family"] == "train" and rec["shift"] == {"factor": "s_b", "value": 3.0}


RECORD_PROBE = """
import json, sys
import numpy as np
import storegym
world = json.loads(sys.argv[1])
env = storegym.StoreEnv(world=world)
obs, _ = env.reset(seed=0)
for t in range(world["T"]):
    obs, *_ = env.step({"price": np.full(world["N"], 5), "order": np.zeros(world["N"], dtype=int)})
rec = env.episode_record()
print(json.dumps({"declared_worlds": rec["declared_worlds"], "world_family": rec["world_family"]}))
"""


@pytest.mark.parametrize("declared", ["train", "dev", None])
def test_record_carries_the_declared_and_loaded_family(declared):
    """14.3, 14.7: declared_worlds is the run's HARNESS_WORLDS, or "none" when unset or empty."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND="dev", HARNESS_WORLDS=declared or "")
    out = subprocess.run([sys.executable, "-c", RECORD_PROBE, json.dumps(K.make_world(family="dev"))],
                         env=env, capture_output=True, text=True, check=False, timeout=120)
    assert out.returncode == 0, out.stderr
    got = json.loads(out.stdout.strip().splitlines()[-1])
    assert got == {"declared_worlds": declared or "none", "world_family": "dev"}


VIEW_PROBE = """
import json, sys
import storegym
env = storegym.StoreEnv(world=json.loads(sys.argv[1]))
storegym.ArmView(env).reset(seed=0)
view = storegym.ArmView(env, train=True)  # building it does not raise; its reset does
try:
    view.reset(seed=0)
    print("served")
except PermissionError:
    print("refused")
"""


@pytest.mark.parametrize("family,declared", [("test", "test"), ("shift", "shift"), ("variant", "shift")])
def test_a_train_view_is_refused_on_sealed_worlds(family, declared):
    """14.5 in env_spec 1.3.2 (D-0134): train=True raises PermissionError at reset on test, shift and
    variant worlds, which load here because the run is official and declares their family; an
    evaluation view on the same world resets."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND="official", HARNESS_WORLDS=declared)
    out = subprocess.run([sys.executable, "-c", VIEW_PROBE, json.dumps(_world(family))],
                         env=env, capture_output=True, text=True, check=False, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().splitlines()[-1] == "refused"
