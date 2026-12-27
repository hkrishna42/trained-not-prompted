"""storegym.world.moved (T2.6c-gaps.md, 2.7; V1 and V7 of T2.6c-words.md; protocol 8.8): the one function that makes a moved
world out of a base world, for the sealed worlds of T2.6 and for a shifted train or dev world alike."""
import json

import pytest
import simkit as K

SHIFTS = [("s_b.down2", {"factor": "s_b", "value": 3 ** (-2 / 3)}), ("s_D.up3", {"factor": "s_D", "value": 1.0}), ("d_L.up4", {"factor": "d_L", "value": 4}),
          ("f_S.down3", {"factor": "f_S", "value": 0.5}), ("s_c.up3", {"factor": "s_c", "value": 3 / 7})]
VARIANTS = [("P31", {"param": "P31", "value": 0.40}), ("P32", {"param": "P32", "value": 1.0}), ("P45", {"param": "P45", "value": 0.10})]
PACKS = [12, 1, 12]
P42 = {"variant": {"param": "P42", "value": 12}, "case_pack": PACKS}
CHANGES = [*((name, {"shift": x}) for name, x in SHIFTS), *((name, {"variant": x}) for name, x in VARIANTS), ("P42", P42), ("constrained", {"pricing_regime": "constrained"})]


@pytest.fixture(autouse=True)
def outside_a_run(monkeypatch):
    """`moved` may check the world it makes, and V16 refuses a simulated one if the tests run under ./h run exec."""
    for name in ("_RUN_KIND", "_DECLARED"):
        monkeypatch.setattr(K.sg().world, name, None)


def moved(*args, **change):
    return K.sg().world.moved(*args, **change)


def base(family, **store):
    return K.make_world(family=family, world_id="SIM_M1-225-1", **store)


@pytest.mark.parametrize("family", ["train", "dev", "test"])
@pytest.mark.parametrize("name, change", CHANGES, ids=[name for name, _ in CHANGES])
def test_a_moved_world_is_its_base_but_for_the_one_change(family, name, change):
    """2.11: it equals its base except for family, ID, base and the one change, and for P42 the packs. The key and the mark
    of simulated worlds are the base's. A shifted test world is a shift world, so the family that the seal reads says what
    the world is; under the constrained regime it stays a test world, and a train or dev world keeps its family always."""
    b = base(family, data_origin="simulated")
    before = json.dumps(b)
    w = moved(b, name, **change)
    assert json.dumps(b) == before
    want = json.loads(before) | {"world_id": f"SIM_M1-225-1.{name}", "base_world_id": "SIM_M1-225-1"}
    if family == "test":
        want["family"] = "shift" if "shift" in change else "variant" if "variant" in change else "test"
    want |= {"shift": change.get("shift"), "variants": [change["variant"]] if "variant" in change else [], "pricing_regime": change.get("pricing_regime", "free")}
    want["skus"]["case_pack"] = change.get("case_pack", want["skus"]["case_pack"])
    assert w == want
    assert json.loads(json.dumps(w, allow_nan=False)) == w  # it goes into a file as it is


@pytest.mark.parametrize("name, change", CHANGES, ids=[name for name, _ in CHANGES])
def test_a_moved_training_world_loads(name, change):
    """8.8. What each change does to the true values is in test_shift.py."""
    loaded = K.sg().load_world(moved(base("train"), name, **change))
    assert loaded.raw["family"] == "train" and loaded.raw["base_world_id"] == "SIM_M1-225-1"


@pytest.mark.parametrize("name, change", CHANGES, ids=[name for name, _ in CHANGES])
@pytest.mark.parametrize("family", ["train", "test"])
def test_a_world_moves_once(family, name, change):
    """V1: `base_world_id` names a base world, and 12.1 combines no variant with a shift."""
    once = moved(base(family), name, **change)
    for other, second in (("s_c.up3", {"shift": SHIFTS[-1][1]}), ("constrained", {"pricing_regime": "constrained"})):
        with pytest.raises(ValueError):
            moved(once, other, **second)


def test_it_takes_one_change():
    """READING: no change at all, and P42 without its packs or packs without P42, are refused too. P42's value alone would
    leave a world that says 12 and has the old packs (D-0110 (7): the loader only records the value)."""
    one = {"shift": SHIFTS[0][1]}, {"variant": VARIANTS[0][1]}, {"pricing_regime": "constrained"}
    assert moved(base("train"), "x", **one[0])
    for change in ({**one[0], **one[1]}, {**one[0], **one[2]}, {**one[1], **one[2]}, {}, {"variant": P42["variant"]}, {"case_pack": PACKS}, {**one[1], "case_pack": PACKS}, {**one[0], "case_pack": PACKS}):
        with pytest.raises((ValueError, TypeError)):
            moved(base("train"), "x", **change)
