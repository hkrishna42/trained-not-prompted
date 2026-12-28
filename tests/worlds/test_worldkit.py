"""The kit itself: its frozen files, and that the tables typed in it are what the documents' rules give. These tests need no
generator, so they pass before it exists. Without them a refusal of the kit's inputs could be the kit's own fault."""
import json
import math
import re

import pytest
import worldkit as K

from analysis.calibration import m5, model, rules
from storegym import assign, params

SHAPES = pytest.mark.parametrize("shape", [K.FULL, K.TINY], ids=["full", "tiny"])
FROZEN = {  # of the files that write_inputs writes. They never change: the generator's freeze rests on them (2.9)
    "calendar": "ed23fad4926ba439a60cc08b083ddceb319271dfd6f6c3dc69a388898a9d4d6b",
    "operating": "2f3b8089e341bad97a711baa1ad07a2ae63bb8e2458c971537ebbeb113859dd3",
    "params": "39c85a1afec47af12b4a7f389fe22078e144b606191ab3c18495135059d4e9c0",
    "test_params": "ed7420996af929da166639fa90973df0762843921a6add9cc179426eb12b39ce",
    "secret": "e4f9336a9ceed97ce5f96525d39db29a6a1d774345ced8af14521d4c3facf513"}


def test_the_frozen_set_never_changes(tmp_path):
    folder = K.write_inputs(tmp_path)
    assert {key: K.sha256(folder / name) for key, name in K.NAMES.items()} == FROZEN


@SHAPES
def test_the_typed_tables_are_what_the_shared_rules_give(shape, tmp_path):
    split, windows = m5.split_stores({s: state for s, (state, _) in shape.stores.items()}), m5.windows(shape.T)
    assert {role: shape.of_role(role) for role in ("train_dev", "reserve")} == {"train_dev": split["train_dev"], "reserve": [split["reserve"]]}
    assert shape.of_role("test") == sorted(split["test"])
    assert shape.windows == {"train": windows["train"], "dev": [windows["dev"]], "test": windows["test"]}
    items, classes, mu = [x.item for x in shape.skus], [x.shelf for x in shape.skus], [x.mu for x in shape.skus]
    assert items == m5.hash_order("sku", items) and classes == rules.shelf_classes(items)
    assert [x.pack for x in shape.skus] == assign.case_packs(mu, classes).tolist()
    assert [x.life for x in shape.skus] == assign.shelf_lives(mu, classes).tolist()
    for x in shape.skus:
        assert rules.source_of(x.beta, x.s, rules.band_of(x.shelf, K.CHOSEN["P30"][0])) == {"source": x.source, "b_hat": K.b_hat(x), "margin": K.margin(x)}
    assert all(rules.price_range(lo, hi) == tuple(span) for _, _, lo, hi, span in shape.departments.values())
    calendar = m5.read_calendar(K.write(tmp_path, K.tables(shape)) / K.NAMES["calendar"], simulated=True)
    names, x = model.shared_columns(calendar.dates, calendar.events, calendar.snap[next(iter(calendar.snap))], model.Spec(**shape.spec))
    ours = K.days_on(shape)
    assert [c for c in names if c.startswith(("event ", "run-up "))] == list(ours)
    assert all({d for d in range(1, len(x) + 1) if x[d - 1, names.index(c)]} == days for c, days in ours.items())
    assert len(calendar.dates) == shape.T + 17


@SHAPES
def test_the_parameter_file_loads(shape, tmp_path):
    folder = K.write(tmp_path, K.tables(shape))
    assert len(params.load(folder / K.NAMES["params"])) == 48


@SHAPES
def test_no_fitted_number_is_also_a_shift_levels(shape):
    """The index shows protocol 8.1's values and their logs. A test that looks there for fitted values would take one of
    them for a fitted one, as it did when TINY had an elasticity of -3.0 and so a margin of 1/3, which is s_b's lowest level."""
    steps = [n / 3 for n in range(-6, 7)]
    shown = {repr(abs(float(x))) for n in steps for x in (3**n, 2**n, 2**n - 1, (10 / 7) ** n - 1, n * math.log(3), n * math.log(2), n * math.log(10 / 7))}
    assert not shown & K.fitted_numbers(K.tables(shape))


def test_the_operating_file_has_the_form_of_the_studys():
    """Its rows are typed in the kit, so that a new word in the study's file cannot change the frozen set."""
    def form(x):
        return {k: form(v) for k, v in x.items()} if isinstance(x, dict) else [form(v) for v in x] if isinstance(x, list) else isinstance(x, str)
    study, ours = json.loads(K.STUDY.read_text()), K.operating_file()
    assert {r["id"] for r in study["parameters"]} == {r["id"] for r in ours["parameters"]}
    for r in ours["parameters"]:
        theirs = K.row_of(study, r["id"])
        assert r["label"] == theirs["label"], r["id"]
        for key in ("default", "range"):
            assert (key in r) == (key in theirs) and form(r.get(key)) == form(theirs.get(key)), (r["id"], key)
        assert ("spec_default" in r) == ("spec_default" in theirs) and r["id"] not in ("P02", "P03", "P04", "P05", "P07", "P25") or r["spec_default"] == theirs["spec_default"]
    assert form(ours["classification_band"]) == form(study["classification_band"])


def test_the_one_place_for_the_key_has_the_documents_formula():
    """By another tool: printf 'prereg-v1|world|<K.SECRET>|SIM_M1|821|1' | shasum -a 256 gives 40a49a7ca3ac43f1496b..."""
    assert K.world_key("SIM_M1", 821, 1) == 0x40A49A7CA3AC and len(K.SECRET) == 64 and set(K.SECRET) <= set("0123456789abcdef")
    assert bytes.fromhex(f"{K.PARAMS_STREAM:x}") == b"params"


def test_no_test_of_the_generator_types_a_real_store_id():
    """V6. M5's store IDs are a state's two letters, an underscore and a digit."""
    files = sorted((K.ROOT / "tests" / "worlds").glob("*.py"))
    assert files and not [f.name for f in files if re.search(r"(?<![A-Z])[A-Z]{2}_\d", f.read_text())]
