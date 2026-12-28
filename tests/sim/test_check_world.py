"""storegym.world.check_world: every rule of the loader but the seal's table, in one place (V5 of T2.6c-words.md; env_spec
14.7 and 16 items 13, 15 and 16; D-0308, D-0309). T2.6 calls it on worlds it may not look at, so an error has to say
which world, which field and which rule, and must not give the value or the SKU's position (T2.6c-gaps.md, 2.10).

CASES has every rule. Each case is a list of worlds that break one rule with different values, or at different positions,
and the names that the error may give to the field. A rule about two fields may name either of them. V16's rule on the
mark of simulated worlds is in test_data_origin.py."""
import copy
import json
import math
import re

import numpy as np
import pytest
import simkit as K

ID = "kit-1"
GONE = object()  # in place of a value: the field is left out


def put(world, *changes):
    """A copy of the world with each (path, value) set."""
    w = json.loads(json.dumps(world))
    for path, value in changes:
        *way, last = path
        at = w
        for step in way:
            at = at[step]
        if value is GONE:
            del at[last]
        else:
            at[last] = value
    return w


FORM = {"n": 3, "t": 4, "w": 6, "h": 6, "world_id": ID}  # lead times 1, 2, 3; shelf lives 3, 0, 5; J_init 3; two departments
BASE = K.make_world(**FORM)
CASES = {}


def case(name, fields, *changes, base=BASE):
    """A rule: each entry of `changes` is one (path, value) or a list of them, and gives one bad world."""
    assert name not in CASES
    CASES[name] = (fields.split(), base, [put(base, *(c if isinstance(c, list) else [c])) for c in changes])


# ------------------------------------------------------------- numbers of the store: (lowest, highest, whole)
STORE = {**dict.fromkeys(["N", "T", "W", "H", "F", "pipeline_bins", "n_dept", "q_max", "n_min"], (1, math.inf, True)), "age_bins": (2, math.inf, True),
         "season_k": (0, 2, True), "j_init": (0, math.inf, True), "terminal_value": (0, 1, False), "picking_share": (0, 1, False), "lambda_max": (1, math.inf, False),
         **dict.fromkeys(["holding_rate", "order_fee", "disposal_rate", "lost_sale_penalty", "d_cap"], (0, math.inf, False))}
ALSO = {"W": "H", "n_dept": "skus.dept", "age_bins": "skus.shelf_life", "pipeline_bins": "skus.lead_time"}  # broken by the same value
for _name, (_lo, _hi, _whole) in STORE.items():
    _fields = f"{_name} {ALSO.get(_name, '')}"
    case(f"{_name} too low", _fields, ([_name], _lo - 1), ([_name], _lo - 3))
    case(f"{_name} not a number", _fields, ([_name], "a"), ([_name], True))
    case(f"{_name} missing", _fields, ([_name], GONE))
    if _hi < math.inf:
        case(f"{_name} too high", _fields, ([_name], _hi + 1), ([_name], _hi + 3))
    if _whole:
        case(f"{_name} not whole", _fields, ([_name], _lo + 0.5), ([_name], _lo + 1.5))

# ------------------------------------------------------------- numbers of the SKUs: (values too low, too high, not whole)
SKUS = {"dept": ([-1, -2], [2, 7], [0.5, 0.25]), "list_price": ([0.0, -2.0], [], []), "unit_cost": ([0.0, -2.0], [], []), "case_pack": ([0, -3], [], [1.5, 2.5]),
        "lead_time": ([0, -1], [], [1.5, 2.5]), "shelf_life": ([-1, -4], [], [2.5, 3.5]), "elasticity": ([], [0.5, 1.5], []), "dispersion": ([0.0099, -1.0], [1_000_001, 2.5e7], []),
        "zero_share": ([-0.25, -1.5], [1.0, 1.75], []), "draw_r": ([0.0, -1.0], [], [])}
for _name, _bad in SKUS.items():
    _fields = f"skus.{_name}" + (" skus.unit_cost" if _name == "list_price" else "")  # a price of nothing is below the cost, too
    for _kind, _values in zip(("too low", "too high", "not whole"), _bad, strict=True):
        if _values:
            case(f"{_name} {_kind}", _fields, *((["skus", _name, i], x) for i in (0, 2) for x in _values))
    case(f"{_name} of too few or too many SKUs", _fields, (["skus", _name], BASE["skus"][_name][:2]), (["skus", _name], BASE["skus"][_name] * 2))
    case(f"{_name} not a number", _fields, (["skus", _name, 0], "a"), (["skus", _name, 2], "b"))
    case(f"{_name} missing", _fields, (["skus", _name], GONE))
case("k just above the ceiling", "skus.dispersion", (["skus", "dispersion", 1], float(np.nextafter(1e6, 2e6))))  # V19
case("a book cost one cent above list", "skus.unit_cost skus.list_price", (["skus", "unit_cost", 0], 2.50), (["skus", "unit_cost", 2], 1.00))  # V20
case("a list price of part of a cent", "skus.list_price", (["skus", "list_price", 0], 2.495), (["skus", "list_price", 1], 5.0625))
case("a cost of part of a cent", "skus.unit_cost", (["skus", "unit_cost", 0], 1.494), (["skus", "unit_cost", 2], 0.5425))
case("a price range outside the grid", "skus.price_range", (["skus", "price_range", 0], [0, 8]), (["skus", "price_range", 2], [-1, 7]))
case("a price range without list", "skus.price_range", (["skus", "price_range", 0], [0, 4]), (["skus", "price_range", 2], [6, 7]))
case("a price range of one end", "skus.price_range", (["skus", "price_range"], [5, 5, 5]))
case("log_base with a day too few or too many", "skus.log_base", (["skus", "log_base"], BASE["skus"]["log_base"][1:]), (["skus", "log_base"], BASE["skus"]["log_base"] + [[0.0] * 3]))
case("log_base not a number", "skus.log_base", (["skus", "log_base", 0, 0], "a"), (["skus", "log_base", 9, 2], "b"))
case("log_base missing", "skus.log_base", (["skus", "log_base"], GONE))
case("an unknown source", "skus.source", (["skus", "source", 0], "DATA"), (["skus", "source", 2], "none"))
case("sources of too few or too many SKUs", "skus.source", (["skus", "source"], ["data"] * 2), (["skus", "source"], ["data"] * 4))
case("source missing", "skus.source", (["skus", "source"], GONE))
for _source in ("edge_inelastic", "edge_elastic", "wrong_sign"):  # 5.2 step 4
    case(f"a draw for {_source}", "skus.draw_r skus.source", *([(["skus", "source", i], _source), (["skus", "draw_r", i], r)] for i, r in ((0, 1.1), (2, 0.9))))
case("skus is no table", "skus", (["skus"], []), (["skus"], "a"))

# ------------------------------------------------------------- the store's other fields
case("an unknown family", "family", (["family"], "holdout"), (["family"], "Train"))
case("no family", "family", (["family"], GONE))
case("H above W", "H W", (["H"], 7), (["H"], 9))
case("a negative key", "world_key", (["world_key"], -1), (["world_key"], -9))
case("a key that is no whole number", "world_key", (["world_key"], "7"), (["world_key"], True), (["world_key"], 1.5))
case("no key", "world_key", (["world_key"], GONE))
case("a base ID that is no text", "base_world_id", (["base_world_id"], 7), (["base_world_id"], ["a"]))
case("another price grid", "price_grid", (["price_grid"], K.GRID[::-1]), (["price_grid", 7], 1.25), (["price_grid"], K.GRID[1:]))
case("no price grid", "price_grid", (["price_grid"], GONE))
case("an unknown regime", "pricing_regime", (["pricing_regime"], "Free"), (["pricing_regime"], "closed"))
case("no regime", "pricing_regime", (["pricing_regime"], GONE))
case("a start date that is none", "start_date", (["start_date"], "2013-02-30"), (["start_date"], "1 March 2013"))
case("no start date", "start_date", (["start_date"], GONE))
_calendar = "calendar calendar.events calendar.snap"
case("an event that is neither 0 nor 1", _calendar, (["calendar", "events", 0, 0], 2), (["calendar", "events", 7, 1], 0.5))
case("a SNAP day that is neither 0 nor 1", _calendar, (["calendar", "snap", 0], 2), (["calendar", "snap", 7], 0.5))
case("events of too few or too many days", _calendar, (["calendar", "events"], BASE["calendar"]["events"][1:]), (["calendar", "events"], BASE["calendar"]["events"] * 2))
case("SNAP days of too few or too many days", _calendar, (["calendar", "snap"], BASE["calendar"]["snap"][1:]), (["calendar", "snap"], BASE["calendar"]["snap"] * 2))
case("an event that is no number", _calendar, (["calendar", "events", 0, 0], "a"), (["calendar", "events", 7, 1], "b"))
case("no calendar", _calendar, (["calendar"], GONE))

# ------------------------------------------------------------- shifts and variants (12, 12.1, 14.7)
_shift = lambda *pairs: [(["shift"], {"factor": f, "value": v}) for f, v in pairs]
_variant = lambda *pairs: [(["variants"], [{"param": p, "value": v}]) for p, v in pairs]
case("an unknown shift factor", "shift shift.factor", *_shift(("s_x", 1.0), ("P31", 0.25)))
for _factor, _values in {"s_b": (0.0, -1.0), "f_S": (0.0, -0.5), "s_D": (-1.0, -1.5), "s_c": (-1.0, -3.0), "d_L": (1.5, 0.25)}.items():
    case(f"{_factor} outside its domain", "shift shift.value", *_shift(*((_factor, v) for v in _values)))
case("a shift by no number", "shift shift.value", *_shift(("s_b", "a"), ("s_b", True)))
case("a shift with a key too few or too many", "shift shift.value", (["shift"], {"factor": "s_b"}), (["shift"], {"factor": "s_b", "value": 3.0, "unit": 1}))
case("an unknown variant", "variants variants.param", *_variant(("P33", 1), ("s_b", 3.0)))
for _param, _values in {"P31": (0.0625, 0.75), "P32": (-0.25, 1.25), "P45": (-0.25, 0.25), "P42": (0, 24)}.items():
    case(f"{_param} outside its range", "variants variants.value", *_variant(*((_param, v) for v in _values)))
case("P42 off the grid of packs", "variants variants.value", *_variant(("P42", 5), ("P42", 7)))
case("two variants", "variants", (["variants"], [{"param": "P31", "value": 0.4}, {"param": "P32", "value": 1.0}]), (["variants"], [{"param": "P45", "value": 0.1}] * 2))
case("variants is no list", "variants", (["variants"], None), (["variants"], {"param": "P31", "value": 0.4}))
case("a variant with a shift", "variants shift", *([*_variant((p, v)), *_shift(("s_c", 3 / 7))] for p, v in (("P31", 0.4), ("P32", 1.0))))
_test = K.make_world(n=3, t=4, w=6, h=6, world_id=ID, family="test")
_agree = "family shift variants"
case("a test world with a shift", _agree, *_shift(("s_c", 3 / 7), ("s_D", 1.0)), base=_test)
case("a test world with a variant", _agree, *_variant(("P31", 0.4), ("P32", 1.0)), base=_test)
case("a shift world without a shift", _agree, (["shift"], None), base=put(_test, (["family"], "shift"), *_shift(("s_c", 3 / 7))))
case("a variant world without a variant", _agree, (["variants"], []), base=put(_test, (["family"], "variant"), *_variant(("P31", 0.4))))

# ------------------------------------------------------------- sizes, for the true lead times and shelf lives (4, 8, 12)
_lead, _life = "skus.lead_time pipeline_bins shift shift.value W", "skus.shelf_life age_bins shift shift.value"
_long = K.make_world(n=3, t=4, w=20, h=6, world_id=ID)
case("a book lead time of no day under a longer true one", "skus.lead_time", *([(["skus", "lead_time", i], 0), *_shift(("d_L", 1))] for i in (0, 2)))
case("no day of lead time left", _lead, *_shift(("d_L", -1), ("d_L", -3)))
case("a lead time beyond the pipeline", _lead, (["skus", "lead_time", 0], 12), (["skus", "lead_time", 2], 15), base=_long)
case("a true lead time beyond the pipeline", _lead, *([(["skus", "lead_time", i], 9), *_shift(("d_L", 3))] for i in (0, 2)), base=_long)
case("a shelf life beyond the age bins", _life, (["skus", "shelf_life", 0], 61), (["skus", "shelf_life", 2], 90))
case("a true shelf life beyond the age bins", _life, *([(["skus", "shelf_life", i], 31), *_shift(("f_S", 0.5))] for i in (0, 2)))
case("a prehistory shorter than a lead time", _lead, (["skus", "lead_time", 0], 7), (["skus", "lead_time", 2], 8))
case("a prehistory shorter than the opening stock", "W j_init", (["j_init"], 7), (["j_init"], 9))

PLAIN = [name for name, (_, base, worlds) in CASES.items() if base is BASE and "family" not in name and all(w["shift"] is None and w["variants"] == [] for w in worlds)]


def refusal(function, world) -> str:
    with pytest.raises(ValueError) as e:
        function(world)
    return str(e.value)


# ---------------------------------------------------------------- what it refuses and says
@pytest.mark.parametrize("name", CASES)
def test_a_refusal_names_the_world_the_field_and_the_rule_and_no_value(name):
    """`world <world_id>: <field>: <rule>`, the rule with its section of env_spec. The text is the same for each bad value
    and for each position, so it can hold neither."""
    fields, base, worlds = CASES[name]
    check = K.sg().world.check_world
    assert check(base) is None
    texts = {refusal(check, w) for w in worlds}
    assert len(texts) == 1, texts
    who, field, rule = texts.pop().split(": ", 2)
    assert who == f"world {ID}" and set(fields) & set(re.findall(r"[\w.]+", field)), field
    assert re.search(r"(env_spec|section) \d", rule), rule


JSON = {"no number": [(["skus", "log_base", 0, 0], math.nan), (["skus", "log_base", 9, 2], math.nan)], "infinite": [(["lambda_max"], math.inf), (["lambda_max"], -math.inf)],
        "a NumPy array": [(["skus", "dispersion"], np.full(3, 2.0)), (["skus", "dispersion"], np.full(3, 7.5))], "a NumPy integer": [(["q_max"], np.int64(17)), (["q_max"], np.int64(23))]}


@pytest.mark.parametrize("what", JSON)
def test_a_world_that_json_cannot_hold_is_refused(what):
    """D-0109. The loader makes its copy through JSON, so it meets such a world before check_world does and still gives
    check_world's error. The text may name the world as a whole in place of the field, so only the form is held."""
    check, load = K.sg().world.check_world, K.sg().load_world
    text, = {refusal(function, put(BASE, change)) for function in (check, load) for change in JSON[what]}
    assert text.startswith(f"world {ID}: ") and re.search(r"D-0109|(env_spec|section) \d", text), text


@pytest.mark.parametrize("bad", [GONE, None, 7, ["a"]], ids=["missing", "null", "a number", "a list"])
def test_a_world_without_a_usable_id_is_called_unnamed(bad):
    check = K.sg().world.check_world
    assert refusal(check, put(BASE, (["world_id"], bad))).startswith("world unnamed: world_id: ")
    assert refusal(check, put(BASE, (["world_id"], bad), (["skus", "dispersion", 0], 0.0))).startswith("world unnamed: ")


@pytest.mark.parametrize("bad", [None, [], "a", 7], ids=str)
def test_what_is_no_world_at_all_is_refused_in_the_same_form(bad):
    for function in (K.sg().world.check_world, K.sg().load_world):
        assert refusal(function, bad).startswith("world unnamed: ")


# ---------------------------------------------------------------- which worlds
def _of(family):
    w = put(BASE, (["family"], family), (["data_origin"], K.FITTED))
    return put(w, *(_shift(("s_c", 3 / 7)) if family == "shift" else _variant(("P31", 0.4)) if family == "variant" else []))


@pytest.mark.parametrize("family", ["train", "dev", "test", "shift", "variant"])
def test_the_rules_are_the_same_for_every_family(family):
    """Item 16: whatever the family. The seal is the loader's alone, so check_world takes a test world here, outside any run."""
    check, good = K.sg().world.check_world, _of(family)
    assert check(good) is None and len(PLAIN) > 100
    for name in PLAIN:
        bad = CASES[name][2][0]
        assert refusal(check, {**bad, **{k: good[k] for k in ("family", "data_origin", "shift", "variants")}}) == refusal(check, bad), name


def test_it_leaves_the_world_as_it_is():
    """T2.6 compares each world with the file it wrote. An adjusted copy would hide a difference. The world is a new one: BASE
    went through the check in the tests above, so what it changes there would stand in both texts here."""
    w = put(K.make_world(**FORM), (["N"], 3.0), (["skus", "case_pack", 0], 4.0), (["shift"], {"factor": "d_L", "value": 1.0}))
    before = json.dumps(w)
    assert K.sg().world.check_world(w) is None and json.dumps(w) == before


# ---------------------------------------------------------------- one copy of the rules
@pytest.mark.parametrize("name", CASES)
def test_the_loader_gives_check_worlds_error_and_has_no_rule_of_its_own(name, monkeypatch):
    """The loader calls it through the module (2.7). Once it is replaced by one that takes everything, a bad world either
    loads or fails while its arrays are built, and never by a rule."""
    world = K.sg().world
    monkeypatch.setattr(world, "_seal", lambda family: None)  # the cases of sealed families are for the rules here, not for the table
    _, base, worlds = CASES[name]
    assert isinstance(world.load_world(base), world.World)
    for w in worlds:
        assert refusal(world.load_world, w) == refusal(world.check_world, w)
    monkeypatch.setattr(world, "check_world", lambda w: None)
    for w in worlds:
        try:
            world.load_world(w)
        except Exception as e:  # noqa: BLE001 - whatever NumPy or Python says of such a world
            assert not str(e).startswith("world"), e


def test_the_loader_hands_check_world_a_copy_of_the_whole_world(monkeypatch):
    world, seen = K.sg().world, []
    assert callable(world.check_world)
    monkeypatch.setattr(world, "check_world", lambda w: seen.append(copy.deepcopy(w)) or w.update(world_key=5))
    mine = put(BASE)
    world.load_world(mine)
    assert seen == [BASE] and mine == BASE


# ---------------------------------------------------------------- the seal and the family
SEALED = "the seal refuses a 'test' world to a run that declared worlds 'none' with kind 'none' (env_spec 14.7)"


def test_the_seal_answers_before_any_rule_and_as_before(monkeypatch):
    """The table's error comes first and stays word for word. A closed world's rules are not even asked."""
    world, asked = K.sg().world, []
    assert callable(world.check_world)
    monkeypatch.setattr(world, "_RUN_KIND", None)
    monkeypatch.setattr(world, "_DECLARED", None)
    monkeypatch.setattr(world, "check_world", asked.append)
    with pytest.raises(PermissionError) as e:
        world.load_world(put(_of("test"), (["skus", "dispersion", 0], 0.0)))
    assert str(e.value) == SEALED and asked == []


@pytest.mark.parametrize("kind, declared", [(None, None), ("dev", "dev"), ("official", "test"), ("official", "shift")])
def test_a_family_that_the_table_does_not_know_goes_on_to_check_world(monkeypatch, kind, declared):
    world = K.sg().world
    monkeypatch.setattr(world, "_RUN_KIND", kind)
    monkeypatch.setattr(world, "_DECLARED", declared)
    for bad in ("holdout", GONE, ["test"]):
        w = put(BASE, (["family"], bad), (["data_origin"], K.FITTED))
        assert refusal(world.load_world, w) == refusal(world.check_world, w)
        assert refusal(world.load_world, w).startswith(f"world {ID}: family: ")


# ---------------------------------------------------------------- V19 and V20: what still loads
@pytest.mark.parametrize("k", [0.01, 1_000_000, 1e6])
def test_both_ends_of_the_dispersions_range_load_and_play(k):
    """V19 and item 15: 1,000,000 itself loads. There the draws are finite, and near a Poisson count's."""
    w = K.make_world(n=3, t=40, w=8, h=8, sku={"dispersion": [k] * 3, "lead_time": [1, 1, 1]}, world_id=ID)
    assert K.sg().world.check_world(w) is None
    demand = K.rollout(K.env_for(w), K.random_policy(1), 0, w["T"]).record["demand"]
    assert np.isfinite(demand).all() and demand.min() >= 0 and demand.sum() > 0


@pytest.mark.parametrize("life, f_S, true", [(3, 2.0, 2), (5, 2.0, 3), (3, 8.0, 1), (7, 0.5, 14)])
def test_a_true_shelf_life_counts_a_half_day_up_and_is_at_least_one_day(life, f_S, true):
    """env_spec 12, P53's row, by hand: max(1, floor(S / f_S + 0.5)). The loader and the generator take it from one function."""
    w = put(K.make_world(n=1, t=4, w=6, h=6, age_bins=16, sku={"shelf_life": [life]}, world_id=ID), *_shift(("f_S", f_S)))
    assert K.sg().world.load_world(w).true.S.tolist() == [true]


def test_a_book_cost_at_list_loads_and_so_does_a_true_cost_above_it():
    """V20 and item 15 read the book cost only. With a margin of 15% the true cost lies above list at s_c = 3/7."""
    world = K.sg().world
    at_list = put(BASE, (["skus", "unit_cost", 0], 2.49))
    thin = put(BASE, (["skus", "list_price", 1], 10.0), (["skus", "unit_cost", 1], 8.5), *_shift(("s_c", 3 / 7)))
    assert world.check_world(at_list) is None and world.check_world(thin) is None
    loaded = world.load_world(thin)
    assert loaded.true.c[1] == pytest.approx(8.5 * 10 / 7) and loaded.true.c[1] > loaded.book.p_ref[1] == 10.0
