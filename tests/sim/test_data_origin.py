"""V16 (T2.6c-words.md; env_spec 14.7 and 16 item 16; D-0308), with the label as events 2926 and 2948 set it: a train, dev,
test, shift or variant world loads in a registered run only if its `data_origin` is "fitted-M5". A smoke run is the
exception. So no result can rest on a world whose parameters were chosen by hand.

Each run kind gets a process of its own, with the runner's variables set before storegym is imported, as in test_seal.py."""
import json
import os
import subprocess
import sys

import pytest
import simkit as K
from test_seal import _world, allowed

FAMILIES = ["train", "dev", "test", "shift", "variant"]
KINDS = [None, "smoke", "dev", "tune", "official", "analysis", "a kind that nobody has added yet"]
MARKS = {"fitted": K.FITTED, "simulated": "simulated", "the label before event 2926": "public-real", "empty": "", "null": None, "missing": "no such key"}

PROBE = """
import json, os, sys
import storegym.world
worlds = json.loads(sys.argv[1])
os.environ.update(json.loads(sys.argv[2]))  # what the process does after import
out = []
for world in worlds:
    said = []
    for function in (storegym.world.check_world, storegym.world.load_world):
        try:
            function(world)
            said.append("loaded")
        except Exception as e:
            said.append(type(e).__name__ + ": " + str(e))
    out.append(said)
print(json.dumps(out))
"""


def _marked(family, mark):
    w = {**_world(family), "data_origin": MARKS[mark]}
    if mark == "missing":
        del w["data_origin"]
    return w


def _ask(worlds, kind, declared=None, after_import=None):
    """What check_world and load_world say to each world, in a run of this kind."""
    assert K.sg().world.check_world
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    if kind is not None:
        env |= {"HARNESS_RUN_KIND": kind, "HARNESS_WORLDS": declared or ""}
    out = subprocess.run([sys.executable, "-c", PROBE, json.dumps(worlds), json.dumps(after_import or {})], env=env, capture_output=True, text=True, check=False, timeout=300)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("kind, declared", [*((k, None) for k in KINDS), ("official", "test"), ("official", "shift"), ("analysis", "dev"), ("dev", "test")], ids=str)
def test_only_the_label_loads_in_a_registered_run(kind, declared):
    """check_world takes every mark, and none, outside a registered run and in a smoke run. Under any other kind it takes
    the label alone. load_world says the same wherever the seal's table lets the family through, and else what the seal says."""
    cases = [(f, m) for f in FAMILIES for m in MARKS]
    refused = {}
    for (family, mark), (check, load) in zip(cases, _ask([_marked(f, m) for f, m in cases], kind, declared), strict=True):
        if kind in (None, "smoke") or mark == "fitted":
            assert check == "loaded", (family, mark)
        else:
            assert check.startswith(f"ValueError: world seal-{family}: data_origin: ") and ("env_spec" in check or "section" in check), (family, mark, check)
            refused.setdefault(family, {})[mark] = check
        if allowed(family, kind, declared):
            assert load == check, (family, mark, load)
        else:
            assert load.startswith("PermissionError: the seal refuses"), (family, mark, load)
    for texts in refused.values():  # V5: one text for every value, so it repeats none
        assert len({texts[m] for m in ("simulated", "the label before event 2926", "empty")}) == 1


@pytest.mark.parametrize("kind", [k for k in KINDS if k])
def test_a_small_configuration_is_never_asked(kind):
    """14.6: they carry no such mark. One that has a mark all the same loads too."""
    assert _ask([_marked("small", m) for m in MARKS], kind) == [["loaded", "loaded"]] * len(MARKS)


def test_the_run_kind_is_the_one_at_import():
    """As for the seal (D-0110 (8)): a process that changes the variable afterwards neither opens this rule nor closes it."""
    world = [_marked("train", "simulated")]
    (check, load), = _ask(world, "analysis", after_import={"HARNESS_RUN_KIND": "smoke"})
    assert "data_origin" in check and load == check
    assert _ask(world, "smoke", after_import={"HARNESS_RUN_KIND": "official"}) == [["loaded", "loaded"]]


def test_a_shifted_training_world_is_asked_too():
    """8.8's shifted train and dev worlds keep their family and their base's mark."""
    worlds = [{**_marked("train", m), "shift": {"factor": "s_c", "value": 3 / 7}} for m in ("fitted", "simulated")]
    (fitted, _), (simulated, _) = _ask(worlds, "tune")
    assert fitted == "loaded" and "data_origin" in simulated
