"""What T2.6 records: open/record.json, sealed/record.json, the file for the arms' authors, and 3.5's split test repeated from
the index alone. Sources: 2.5 and 2.6, V2, V8 and V9, protocol 3.5, 4.3 and 11.2, env_spec 5.2 and 10.

READING C, in test-engineer's report: for the scope "position", `columns`, `value` and each entry of `moved_by` are lists by
SKU, with null or an empty list where a SKU has none."""
import ast
import copy
import dataclasses
import math
from itertools import islice
from statistics import fmean

import numpy as np
import pytest
import worldkit as K

import storegym

OPEN = {"limits", "drawn_skus", "envelope", "shelf_life", "event_names", "fixed_inputs", "held", "constant_in_files", "fixed_inputs_hold_in_test_worlds", "truncated_mass", "draws",
        "unique_items", "split_test"}
SEALED = {"draws", "unique_items", "truncated_mass", "spread", "not_constant_here"}
NUMBERS = ("mean", "smallest", "largest")  # V9


@pytest.fixture(params=["full", "tiny"])
def run(request):
    return request.getfixturevalue(request.param)


def close(x):
    return pytest.approx(x, rel=1e-9, abs=1e-12)


def test_the_two_records_have_the_interfaces_keys(run):
    """A mark that says "simulated" may stand beside them."""
    assert set(run.open_record) - {"data_origin"} == OPEN and set(run.sealed_record) - {"data_origin"} == SEALED


def test_the_open_record_gives_the_limits_and_the_number_of_drawn_skus(run):
    assert run.open_record["limits"] == close(K.LIMIT)
    assert run.open_record["drawn_skus"] == run.shape.envelope["elasticity"]["drawn_skus"] == sum(x.source in ("data", "weak") for x in run.shape.skus)
    ends = {f: run.open_record["envelope"][f] for f in ("s_b", "s_D")}
    for f, e in (("s_b", run.shape.envelope["elasticity"]), ("s_D", run.shape.envelope["level"])):
        assert ends[f]["up"]["end"] == close(math.log(e["up"])) and ends[f]["down"]["end"] == (close(-math.log(e["down"])) if e["down"] else "infinite")


def test_the_true_shelf_lives_follow_env_spec_12(run):
    """max(1, floor(S / f + 0.5)) for perishables. At f = 2 a life of 7 or 5 days lies on a half day, which counts up."""
    f = {x["name"]: x["value"] for x in run.index["levels"] if x["factor"] == "f_S"}
    lives = [x.life for x in run.shape.skus]
    assert (f["f_S.up3"], f["f_S.down3"]) == (2.0, 0.5)
    assert run.open_record["shelf_life"] == {name: {"book": lives, "true": [max(1, math.floor(s / v + 0.5)) if s else 0 for s in lives]} for name, v in f.items()}
    typed = {"full": [0, 0, 6, 0, 11, 9, 3, 4, 2, 0], "tiny": [0, 3, 0, 11, 4]}[run.shape.name]
    assert run.open_record["shelf_life"]["f_S.up3"]["true"] == typed


def test_the_event_columns_have_v8s_names(run):
    """The parameter file's own keys are "event <event>" and "run-up <event>"."""
    leads = run.shape.spec["leads"]
    assert run.open_record["event_names"] == [n for c in run.shape.columns for n in ([c, f"{c} run-up"] if leads else [c])]


def test_a_run_up_column_is_named_by_its_event_column_when_types_are_selected(tmp_path):
    """The ruling of 27 December on V8: "the name of its event column, a space and the word run-up"."""
    built = K.build(tmp_path, K.tables(dataclasses.replace(K.TINY, spec={**K.TINY.spec, "leads": 3})))
    assert built.open_record["event_names"] == ["SIM_Quarter", "SIM_Quarter run-up", "SIM_Zone", "SIM_Zone run-up", "SIM_area", "SIM_area run-up"]
    world = next(w for w in built.worlds.values() if w["world_id"] == "SIM_C3-641-1")
    ones = [[day for day, row in enumerate(world["calendar"]["events"], 641) if row[c]] for c in range(6)]
    assert ones == [[760], [757, 758, 759], [], [], [700], [697, 698, 699]]


# ---------------------------------------------------------------- the draws and what they leave out
def numbers_of(run, world_id) -> dict:
    """A base world's draw from its key, with the logs of both ratios by SKU."""
    store, first, draw = world_id.split("-")
    depts, skus = sorted(run.shape.departments), run.shape.skus
    z_dept, e_sku, z_level, e_level = K.normals(K.world_key(store, int(first), int(draw)), len(depts), len(skus))
    rows, at = run.item_stores({"store": store, "first_day": int(first)})
    score = [x.loading * z_dept[depts.index(x.dept)] + math.sqrt(1 - x.loading**2) * e for x, e in zip(skus, e_sku, strict=True)]
    return {"z_dept": list(z_dept), "e_sku": list(e_sku), "z_level": list(z_level), "e_level": list(e_level),
            "log_r": [K.log_ratio(x.s, z, K.LIMIT["elasticity"]) if x.source in ("data", "weak") else 0.0 for x, z in zip(skus, score, strict=True)],
            "log_level_ratio": [K.log_ratio(r["level_se"][at], z, K.LIMIT["level"]) for r, z in zip(rows, e_level, strict=True)]}


def ids(run, *folders) -> list[str]:
    return [w["world_id"] for _, w in run.pairs(*folders)]


def test_each_record_has_the_draws_of_its_own_base_worlds(run):
    """The train and dev worlds' in the open one, the test worlds' in the sealed one (V6)."""
    for record, folders in ((run.open_record, ("open/train", "open/dev")), (run.sealed_record, ("sealed/test",))):
        assert set(record["draws"]) == set(ids(run, *folders))
        for world_id, got in record["draws"].items():
            want = numbers_of(run, world_id)
            assert set(got) == set(want) and all(got[k] == close(want[k]) for k in want)


def mass(s: float, limit: float) -> float:
    """env_spec 5.2: 1 - (Phi(a/s) - Phi(-a/s)), here in per cent (V9)."""
    return 100 * 2 * K.below(-limit / s)


def summary(values) -> dict:
    return dict(zip(NUMBERS, (fmean(values), min(values), max(values)), strict=True))


def by_window(run, *splits) -> dict:
    """{"<store>-<first day>": the mass of each item-store}. The two draws of a test store-window share one entry."""
    out = {}
    for split in splits:
        for store in run.shape.of_role("test" if split == "test" else "train_dev"):
            for first, _ in run.shape.windows[split]:
                rows, at = run.item_stores({"store": store, "first_day": first})
                out[f"{store}-{first}"] = [mass(r["level_se"][at], K.LIMIT["level"]) for r in rows]
    return out


def test_the_truncated_masses_are_in_per_cent_and_count_each_item_store_and_window_once(run):
    by_sku = [mass(x.s, K.LIMIT["elasticity"]) if x.source in ("data", "weak") else None for x in run.shape.skus]
    got, ours, theirs = run.open_record["truncated_mass"], by_window(run, "train", "dev"), by_window(run, "test")
    assert set(got) == {"elasticity", "level"} and set(got["elasticity"]) == {"by_sku", *NUMBERS} and set(got["level"]) == {"by_window", *NUMBERS}
    assert got["elasticity"]["by_sku"] == [x if x is None else close(x) for x in by_sku]  # pytest.approx takes no None
    assert {k: got["elasticity"][k] for k in NUMBERS} == close(summary([x for x in by_sku if x is not None]))
    flat = lambda table: [x for row in table.values() for x in row]
    for level, table, all_of in ((got["level"], ours, flat(ours)), (run.sealed_record["truncated_mass"]["level"], theirs, flat(ours) + flat(theirs))):
        assert set(level["by_window"]) == set(table) and all(level["by_window"][k] == close(row) for k, row in table.items())
        assert {k: level[k] for k in NUMBERS} == close(summary(all_of))


def test_without_a_drawn_sku_there_is_no_mass(tmp_path):
    t = K.tables(K.TINY)
    for i, (beta, source, b, g) in enumerate([(-1.0, "edge_inelastic", 1 / 0.35, 0.35), (-1.0, "edge_inelastic", 1 / 0.45, 0.45)]):
        t.params["fitted"]["skus"][i].update(beta_tilde=beta, source=source, b_hat=b, margin=g)
    t.params["fitted"]["envelope"]["elasticity"] = {"drawn_skus": 0, "up": None, "down": None}
    built = K.build(tmp_path, t)
    assert built.open_record["truncated_mass"]["elasticity"] == {"by_sku": [None] * 5, "mean": None, "smallest": None, "largest": None}
    assert built.open_record["drawn_skus"] == 0 and all(w["skus"]["draw_r"] == [1.0] * 5 for w in built.worlds.values())


def test_the_number_of_unique_items_is_protocol_11_2s(run):
    """A book tuple of department, list price, unit cost, case pack, lead time and shelf life that no other SKU has."""
    shared = {"SIM_A3-405-1", "SIM_A1-821-1", "SIM_A1-821-2"}  # the kit gives two SKUs of one department all six alike there
    want = {i: len(run.shape.skus) - 2 * (run.shape.name == "full" and i in shared) for i in ids(run, "open/train", "open/dev", "sealed/test")}
    assert run.open_record["unique_items"] | run.sealed_record["unique_items"] == want
    assert set(run.open_record["unique_items"]) == set(ids(run, "open/train", "open/dev"))


def test_two_items_that_differ_in_their_list_price_alone_are_unique(tmp_path):
    """The same two SKUs, one of them a cent dearer. By hand, their unit costs stay equal: 1.30 (1 - 1/2.9) = 0.8517 and
    1.31 (1 - 0.35) = 0.8515, both 0.85."""
    t = K.tables(K.FULL)
    row = next(r for r in t.params["fitted"]["item_stores"] if (r["item"], r["store"]) == ("SIM_item_04", "SIM_A3"))
    assert row["list_price_cents"][1] == 130
    row["list_price_cents"][1] = 131
    built = K.build(tmp_path, t)
    skus = built.worlds["open/train/SIM_A3-405-1.json"]["skus"]
    assert [(skus["list_price"][i], skus["unit_cost"][i]) for i in (0, 3)] == [(1.30, 0.85), (1.31, 0.85)] and built.open_record["unique_items"]["SIM_A3-405-1"] == 10


# ---------------------------------------------------------------- the fixed inputs (2.6)
EVERY, STORE, POSITION = "every position", "store", "position"
SCOPE = {"pipeline": EVERY, "lead_time": EVERY, "order_fee": STORE, "holding_rate": STORE, "disposal_rate": STORE, "pricing_regime": STORE,
         **dict.fromkeys(("case_pack", "shelf_life", "category", "price_range", "price_hist", "on_hand", "spoiled_hist"), POSITION)}
G1 = {"pipeline": 0.0, "lead_time": 1.0, "order_fee": 0.25, "holding_rate": 0.25, "disposal_rate": 0.0, "pricing_regime": 0.0}


def entries(run) -> dict:
    listed = run.open_record["fixed_inputs"]
    assert all(set(e) == {"field", "columns", "scope", "value", "rule", "moved_by"} for e in listed) and len({e["field"] for e in listed}) == len(listed)
    return {e["field"]: e for e in listed}


def at_list(run) -> list[bool]:
    """The SKUs whose department may charge the list price alone. env_spec 6 clips every price to it, and the prehistory has it."""
    return [run.shape.departments[x.dept][4] == [5, 5] for x in run.shape.skus]


def longer(run) -> dict:
    """{level that lengthens shelf lives: the columns of on_hand from the book life to the true life less 1, by SKU}."""
    return {name: [list(range(book, true)) for book, true in zip(x["book"], x["true"], strict=True)] for name, x in run.open_record["shelf_life"].items() if name.startswith("f_S.down")}


def test_the_fixed_inputs_are_those_of_env_specs_rules(run):
    e = entries(run)
    prices = e.setdefault("price_hist", {"scope": POSITION, "columns": [[]] * len(at_list(run)), "value": [None] * len(at_list(run))})  # wanted only where it names a SKU
    assert {field: x["scope"] for field, x in e.items()} == SCOPE
    assert {field: x["value"] for field, x in e.items() if x["scope"] != POSITION} == G1 and e["pipeline"]["columns"] == list(range(12))
    skus = run.shape.skus
    assert (e["case_pack"]["value"], e["shelf_life"]["value"]) == ([x.pack for x in skus], [x.life for x in skus])
    assert e["price_range"]["value"] == [run.shape.departments[x.dept][4] for x in skus]
    assert [c or [] for c in e["on_hand"]["columns"]] == [list(range(x.life, 61)) if x.life else [] for x in skus]  # READING C
    assert [c or [] for c in prices["columns"]] == [list(range(28)) if x else [] for x in at_list(run)] and prices["value"] == [1.0 if x else None for x in at_list(run)]


def test_each_fixed_input_names_what_can_move_it(run):
    """Nothing moves price_hist where the list price is the only level: not the constrained regime, and no variant."""
    e = entries(run)
    moved_by = {field: x["moved_by"] or {} for field, x in e.items()}
    names = {"pipeline": {x["name"] for x in run.index["levels"] if x["factor"] == "d_L"}, "order_fee": {"P32"}, "holding_rate": {"P31"}, "disposal_rate": {"P45"},
             "pricing_regime": {"constrained"}, "case_pack": {"P42"}, "on_hand": set(longer(run))}
    assert {field: set(x) for field, x in moved_by.items()} == {field: names.get(field, set()) for field in e}
    assert moved_by["pipeline"] == {f"d_L.up{m}": list(range(m)) for m in range(1, 7)}
    assert [bool(c) for c in moved_by["case_pack"]["P42"]] == [0 < x.life and x.pack < 12 for x in run.shape.skus]  # 2.6: "for perishables with a pack below 12"
    assert {name: [c or [] for c in by_sku] for name, by_sku in moved_by["on_hand"].items()} == longer(run)  # READING C


def episode(world, days: int, seed: int = 3):
    """The observations of an episode under random prices and orders, day 0 first."""
    env, rng, n = storegym.StoreEnv(world=world), np.random.default_rng(seed + 2), world["N"]
    yield env.reset(seed=seed)[0]
    for _ in range(days):
        yield env.step({"price": rng.integers(0, 8, n), "order": rng.integers(0, 4, n)})[0]


def test_in_simulated_episodes_every_fixed_input_holds(run):
    """The list is compared with what the simulator shows, in every open world. No arm plays, only random actions."""
    e, at = entries(run), run.shape.skus
    shown = 0
    for _, w in run.pairs("open/train", "open/dev"):
        for o in episode(w, 60):
            shown += 1
            assert all((o[field] == value).all() for field, value in run.open_record["held"].items())
            assert o["case_pack"].tolist() == e["case_pack"]["value"] and o["shelf_life"].tolist() == e["shelf_life"]["value"] and o["price_range"].tolist() == e["price_range"]["value"]
            for i, columns in enumerate(e["on_hand"]["columns"]):
                assert not o["on_hand"][i, columns or []].any() and (at[i].life or not o["spoiled_hist"][i].any())
                assert "price_hist" not in e or (o["price_hist"][i, e["price_hist"]["columns"][i] or []] == e["price_hist"]["value"][i]).all()
    assert shown == 61 * len(run.pairs("open/train", "open/dev"))


def named(run, observation) -> dict:
    """{field: which of its numbers the two lists of the open record name}, a mask of the observation's shape."""
    masks = {field: np.zeros(x.shape, dtype=bool) for field, x in observation.items()}
    for e in run.open_record["fixed_inputs"]:
        mask = masks[e["field"]]
        for i in range(len(mask)):
            columns = e["columns"][i] if e["scope"] == POSITION else e["columns"]
            if mask.ndim == 1:
                mask[i] = bool(columns)
            else:
                mask[i, columns or []] = True
    for e in run.open_record["constant_in_files"]:
        masks[e["field"]][:, e["columns"]] = True
    return masks


def test_every_input_that_never_moves_is_named_and_no_other(run):
    """Protocol 10.10, row T2.6: "the list of observation inputs (env_spec 10, by field, SKU position and bin) that env_spec's
    rules fix at one value ... for every action sequence" (prof-stats r1, major). The other test sees whether what is listed
    holds; this one sees what is left out.

    Each open world is played whole, with random prices and orders, as it is and with e^-4 of its demand. The rules fix an
    input whatever the fitted numbers are, and only slow sales let stock grow as old as every bin of on_hand. The number of
    rounds is twice what was needed: after one round no further input moved, up to twelve rounds."""
    low = high = None
    for _, w in run.pairs("open/train", "open/dev"):
        for seed, less in ((1, 0), (1, 4), (2, 0), (2, 4)):
            world = {**w, "skus": {**w["skus"], "log_base": (np.array(w["skus"]["log_base"]) - less).tolist()}}
            for o in episode(world, w["T"], seed):
                low = {k: np.minimum(low[k], x) for k, x in o.items()} if low else o
                high = {k: np.maximum(high[k], x) for k, x in o.items()} if high else o
    still, listed = {k: low[k] == high[k] for k in low}, named(run, low)
    assert {k: np.argwhere(still[k] & ~listed[k]).tolist() for k in still if (still[k] & ~listed[k]).any()} == {}, "never moved, and in neither list"
    assert {k: np.argwhere(listed[k] & ~still[k]).tolist() for k in still if (listed[k] & ~still[k]).any()} == {}, "listed, and moved"


def test_under_a_shift_the_named_columns_move_and_no_other(run):
    """Longer lead times fill the pipeline's first columns, and longer lives leave stock beyond the book life."""
    e, base = entries(run), run.pairs("open/train")[0][1]
    for x in run.index["levels"]:
        if x["factor"] != "d_L" and x["name"] not in longer(run):
            continue
        days = list(islice(episode(storegym.world.moved(base, x["name"], shift={"factor": x["factor"], "value": x["value"]}), 60), 61))
        if x["factor"] == "d_L":
            assert {c for o in days for c in np.flatnonzero(o["pipeline"].any(axis=0))} == set(e["pipeline"]["moved_by"][x["name"]])
        else:
            beyond = [{c for o in days for c in np.flatnonzero(o["on_hand"][i]) if sku.life and c >= sku.life} for i, sku in enumerate(run.shape.skus)]
            assert all(seen <= set(named) for seen, named in zip(beyond, longer(run)[x["name"]], strict=True)) and any(beyond)


def test_held_is_what_ppos_training_takes_as_fixed(run):
    """Protocol 4.3's set C at the G1 values, as experiments/ppo/train.py has it. Read as text: no arm is imported."""
    tree = ast.parse((K.ROOT / "experiments" / "ppo" / "train.py").read_text())
    theirs = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and [t.id for t in n.targets if isinstance(t, ast.Name)] == ["FIXED_G1"])
    assert run.open_record["held"] == theirs == G1 and run.open_record["fixed_inputs_hold_in_test_worlds"] is True


def constant_columns(found) -> dict:
    """{event column: its value}, whether an entry has one column or several."""
    out = {}
    for e in found:
        assert set(e) == {"field", "columns", "value"} and e["field"] == "cal_events"  # of the open worlds' files nothing else is constant
        for k, c in enumerate(e["columns"]):
            out[c] = e["value"][k] if isinstance(e["value"], list) else e["value"]
    return out


def seen(run, *splits) -> set[int]:
    """The event columns that are 1 on a day which some world of these splits shows: from its first day to F days after its last."""
    shown = {d for s in splits for a, b in run.shape.windows[s] for d in range(a, b + 15)}
    return {c for c, days in enumerate(K.days_on(run.shape).values()) if days & shown}


def test_the_columns_constant_in_the_open_files_are_named_and_what_a_test_world_shows_is_sealed(run):
    """prof-stats' M1 and the integrity-auditor's N6: the open list is made from the open worlds alone."""
    columns = set(range(len(run.open_record["event_names"])))
    silent = columns - seen(run, "train", "dev")
    assert constant_columns(run.open_record["constant_in_files"]) == dict.fromkeys(silent, 0) and silent
    assert set(constant_columns(run.sealed_record["not_constant_here"])) == silent & seen(run, "test") != set()


# ---------------------------------------------------------------- the spread labels (V2)
def statistic(run, world_id, factor) -> float:
    draw = numbers_of(run, world_id)
    if factor == "s_b":  # the mean over SKUs of ln|beta|
        return fmean(math.log(K.b_hat(x)) + r for x, r in zip(run.shape.skus, draw["log_r"], strict=True))
    store, first, _ = world_id.split("-")
    rows, at = run.item_stores({"store": store, "first_day": int(first)})
    return fmean(r["level"][at] + x + math.log(1 - r["zero_share"]) for r, x in zip(rows, draw["log_level_ratio"], strict=True))


@pytest.mark.parametrize("factor", ["s_b", "s_D"])
def test_a_levels_label_says_how_many_test_worlds_lie_in_the_train_worlds_range(full, factor):
    """The count at zero shift stands beside it. FULL has the study's twelve test worlds; its range is that of four train worlds."""
    got = full.sealed_record["spread"][factor]
    train, test = ([statistic(full, i, factor) for i in ids(full, f)] for f in ("open/train", "sealed/test"))
    assert set(got) == {"train_range", "test", "unshifted", "levels"}
    assert got["train_range"] == close([min(train), max(train)]) and got["test"] == close(dict(zip(ids(full, "sealed/test"), test, strict=True)))
    inside = lambda shift: sum(min(train) <= x + shift <= max(train) for x in test)
    levels = {x["name"]: math.log(x["value"] if factor == "s_b" else 1 + x["value"]) for x in full.index["levels"] if x["factor"] == factor}
    words = lambda n: {0: "outside", 12: "inside"}.get(n, f"inside for {n} of 12 test worlds")
    assert got["unshifted"] == inside(0.0)
    assert got["levels"] == {name: {"inside": inside(shift), "label": words(inside(shift))} for name, shift in levels.items()}


def test_the_other_three_families_are_always_outside(run):
    """Protocol 3.5. There is no count."""
    for factor in ("d_L", "f_S", "s_c"):
        levels = run.sealed_record["spread"][factor]["levels"]
        assert set(levels) == {x["name"] for x in run.index["levels"] if x["factor"] == factor}
        assert {(x["label"], x.get("inside")) for x in levels.values()} == {("outside", None)}


# ---------------------------------------------------------------- the file for the arms' authors
def floats(x):
    if isinstance(x, dict | list):
        for v in x.values() if isinstance(x, dict) else x:
            yield from floats(v)
    elif isinstance(x, float):
        yield x


def test_the_arms_file_has_the_constant_inputs_the_event_names_and_the_levels(run):
    """The ruling of 27 December (prof-rl on T2.6d): an arm's author opens neither a world nor a record."""
    want = {"data_origin": "simulated", "levels": run.index["levels"], **{k: run.open_record[k] for k in ("fixed_inputs", "held", "constant_in_files", "event_names")}}
    assert set(want) == K.ARMS_KEYS and run.arms == want


def test_the_arms_file_holds_no_draw_and_no_fitted_value(run):
    text = (run.out / K.ARMS).read_text() if run.arms else ""
    closed = [run.open_record["draws"], run.open_record["truncated_mass"], run.sealed_record]
    numbers = {n for n in (repr(x).lstrip("-") for x in floats(closed)) if len(n) > 7}  # not 0.0 or 1.0, which prove nothing
    assert len(numbers) > 100 and not (numbers | K.fitted_numbers(run.tables)) & K.decimals_in(text)
    assert not [w for w in run.index["worlds"] if w["world_id"] in text]


# ---------------------------------------------------------------- the split test, from the index alone (protocol 3.5)
def failed_points(index) -> set[int]:
    """The points of 3.5's split test that the index alone can show, with store, first day and draw in place of the key.
    It opens no world, so it can also read the study's committed index. Point 6 needs the draws: the generator checks it."""
    roles = {role: {s for s, x in index["stores"].items() if x["role"] == role} for role in ("train_dev", "test", "reserve")}
    window = {split: [(w["first_day"], w["last_day"]) for w in index["windows"] if w["split"] == split] for split in ("train", "dev", "test")}
    last_day, bad = max(b for _, b in window["test"]), set()
    ours = [w for w in index["worlds"] if w["path"].startswith("open/")]
    theirs = [w for w in index["worlds"] if w["path"].startswith("sealed/")]
    places = [(w["store"], w["first_day"], w["draw"]) for w in index["worlds"] if w["base_world_id"] is None]
    if {(w["store"], w["first_day"]) for w in ours} & {(w["store"], w["first_day"]) for w in theirs} or len(set(places)) < len(places) or not ours or not theirs:
        bad.add(1)
    starts = range(last_day - 775, 7 * 26, -180)
    if window != {"train": sorted((a, a + 179) for a in starts), "dev": [(last_day - 567, last_day - 388)], "test": [(last_day - 359, last_day - 180), (last_day - 179, last_day)]}:
        bad.add(2)
    if roles["reserve"] & ({w["store"] for w in index["worlds"]} | {s for r in index["reads"] for s in r["stores"]}) or len(roles["reserve"]) != 1:
        bad.add(3)
    ends = {"fit": window["dev"][0][1], "P22": window["train"][-1][1], "P19_P20": window["train"][-1][1]}
    for r in index["reads"]:
        where, stores = (r["file"], r["purpose"]), set(r["stores"])
        if where[1] in ends and (where[0] != "params" or not stores <= roles["train_dev"] or r["last_day"] > ends[where[1]]):
            bad.add(4)
        if where[1] == "test_fit" and (where[0] != "test_params" or not stores <= roles["test"] or r["last_day"] > last_day):
            bad.add(4)
        if where[1] == "sku_rule" and r["table"] == "sales" and not stores <= roles["train_dev"]:
            bad.add(5)
    if {(r["file"], r["purpose"]) for r in index["reads"]} != {("params", p) for p in ("sku_rule", *ends)} | {("test_params", "test_fit")}:
        bad.add(4)
    return bad


def test_the_split_test_holds_in_the_index_and_in_the_record(run):
    assert failed_points(run.index) == set()
    points = run.open_record["split_test"]
    assert set(points) == set("123456") and all(set(x) == {"compared", "holds"} and x["holds"] is True for x in points.values())


def read_of(index, purpose, table="sales"):
    return next(r for r in index["reads"] if (r["purpose"], r["table"]) == (purpose, table))


@pytest.mark.parametrize("point, change", [
    (1, lambda i: i["worlds"][0].update(store="SIM_C3", first_day=641)), (2, lambda i: i["windows"][0].update(last_day=406)),
    (3, lambda i: read_of(i, "fit")["stores"].append("SIM_C2")), (4, lambda i: read_of(i, "fit")["stores"].append("SIM_C3")), (4, lambda i: read_of(i, "P22").update(last_day=405)),
    (4, lambda i: read_of(i, "fit").update(purpose="another")), (5, lambda i: read_of(i, "sku_rule")["stores"].append("SIM_C3"))])
def test_that_split_test_can_fail(tiny, point, change):
    index = copy.deepcopy(tiny.index)
    change(index)
    assert point in failed_points(index)
