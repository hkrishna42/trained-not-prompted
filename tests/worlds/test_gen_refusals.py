"""What the generator refuses (2.8), V5's step after the writing, and that no refusal shows a value of the two parameter files.

Each case changes one thing in the small set. The files' hashes are put right afterwards, so that nothing but the change
can be the reason. A refusal before the writing leaves no file behind and ends with exit status 2."""
import copy
import datetime as dt
import inspect
import json
import re

import numpy as np
import pytest
import worldkit as K
from simkit import FITTED
from test_gen_sealed import fit_moved

import storegym.world
from analysis.calibration import m5


def refused(done, out, says, tables) -> None:
    """`says` is a pattern that the message has to have, or several."""
    assert done.status == 2, done.text
    assert all(re.search(one, done.text) for one in ([says] if isinstance(says, str) else says)), done.text
    assert not K.fitted_shown(tables, done.text) and tables.secret not in done.text, done.text
    assert not out.exists() or not list(out.iterdir())


def refused_without_a_number(folder, says, t) -> str:
    """The command is refused, and in the same words once every key, every draw and every number of the test stores' file is
    another one. So the message gives none of them. Nobody may see them, and a run's log goes into git (V5 and V6)."""
    said = []
    for change in (lambda: None, lambda: fit_moved(t.test_params, "zero_share")):  # which is 0 without zero inflation
        change()
        done = K.command(*K.argv(K.write(folder / "in", t), folder / "out", "--simulated"))
        refused(done, folder / "out", says, t)
        said.append(done.text)
        t.secret = t.secret[::-1]
    assert said[0] == said[1]
    return said[0]


def fitted(t):
    return t.params["fitted"]


def read_of(table, purpose, kind="sales") -> dict:
    return next(r for r in table["inputs"] if (r["purpose"], r["table"]) == (purpose, kind))


def another_first_date(t):
    for row in t.calendar:
        row["date"] = (dt.date.fromisoformat(row["date"]) + dt.timedelta(days=7)).isoformat()  # the same weekdays


def a_window_moved(t):
    fitted(t)["windows"][0].update(first_day=218, last_day=397, start_date=K.date_of(218).isoformat())


def a_window_twice(t):
    fitted(t)["windows"].append(dict(fitted(t)["windows"][0]))
    for row in fitted(t)["item_stores"]:
        for key in ("list_price_cents", "level", "level_se"):
            row[key].append(row[key][0])


def positions_swapped(t):
    skus = fitted(t)["skus"]
    skus[0], skus[2] = skus[2], skus[0]


def the_reserve_store_fitted(t):
    fitted(t)["item_stores"] += [{**copy.deepcopy(r), "store": "SIM_C2"} for r in fitted(t)["item_stores"]]


def no_sku_is_drawn(t):
    """The two drawn SKUs' estimates now lie beyond the band's inelastic edge, with what env_spec 5.2, steps 2 and 3, gives for
    that. The envelope keeps its ends and counts none."""
    for sku, g in zip(fitted(t)["skus"], (0.35, 0.45), strict=False):
        sku.update(beta_tilde=-1.0, source="edge_inelastic", b_hat=1 / g, margin=g)
    fitted(t)["envelope"]["elasticity"]["drawn_skus"] = 0


def another_states_snap_days(t):
    t.calendar = [{k.replace("snap_CC", "snap_AA"): v for k, v in row.items()} for row in t.calendar]


CASES = {  # {what is wrong: (the change, what the message has to name)}. An error names the file or the world, the field and the rule (2.2)
    # the files against each other
    "another mark in the parameter file": (lambda t: t.params.update(data_origin=FITTED), "data_origin"),
    "another mark in the test stores' file": (lambda t: t.test_params.update(data_origin=FITTED), "data_origin"),
    "another specification in the test stores' file": (lambda t: t.test_params["specification"].update(leads=3), "specification"),
    "another value in the operating file": (lambda t: K.row_of(t.operating, "P31").update(default=0.3), "P31"),
    "another value in a text row": (lambda t: K.row_of(t.operating, "P07").update(spec_default="48"), "P07"),
    "another range in the operating file": (lambda t: K.row_of(t.operating, "P38")["range"].update(medium=[1, 5]), "P38"),
    "another band in the operating file": (lambda t: t.operating["classification_band"].update(perishable=[0.25, 0.44]), "classification_band"),
    # the calendar
    "a calendar that begins a week later": (another_first_date, "start_date|calendar"),
    "a calendar one day too short": (lambda t: t.calendar.pop(), "calendar"),
    "a calendar without the SNAP days of a store's state": (another_states_snap_days, "(?i)snap"),  # env_spec 10, cal_snap
    "episodes of another length than the windows": (lambda t: K.set_parameter(t, "P02", spec_default="150"), "P02"),  # protocol 3.5: "a 180-day window"
    # rows whose value the shared code has typed in, so that another one would be ignored without a word (prof-stats r1, minor)
    "another number of items than the code's": (lambda t: K.set_parameter(t, "P01", spec_default="40"), "P01"),
    "another number of weeks behind the list price than the code's": (lambda t: K.set_parameter(t, "P08", spec_default="25"), "P08"),
    "other shares at the price bounds than the code's": (lambda t: K.set_parameter(t, "P21", spec_default="0.02, 0.98"), "P21"),
    "other shares of the shelf-life classes than the code's": (lambda t: K.set_parameter(t, "P37", default={"short": 0.2, "medium": 0.3, "non_perishable": 0.5}), "P37"),
    # the elasticity envelope and the sources: it has two ends where a SKU is drawn and none where no SKU is (protocol 8.2; prof-stats r1, minor)
    "no envelope beside drawn SKUs": (lambda t: fitted(t)["envelope"]["elasticity"].update(up=None, down=None), "envelope"),
    "an envelope with one end": (lambda t: fitted(t)["envelope"]["elasticity"].update(up=None), "envelope"),
    "an envelope of another number of drawn SKUs": (lambda t: fitted(t)["envelope"]["elasticity"].update(drawn_skus=3), "envelope"),
    "an envelope without a drawn SKU": (no_sku_is_drawn, "envelope"),
    "a demand-level envelope with one end": (lambda t: fitted(t)["envelope"]["level"].update(up=None), "envelope"),
    # what the shared functions give for the same inputs
    "a store in another state": (lambda t: fitted(t)["stores"].update(SIM_C2="BB"), "store"),
    "an item-store in another state than its store": (lambda t: t.test_params["item_stores"][0].update(state="BB"), "state"),
    "a window at another place": (a_window_moved, "window"),
    "two SKUs at each other's positions": (positions_swapped, "sku|position|item"),
    "another shelf-life class": (lambda t: fitted(t)["skus"][0].update(shelf_class="medium"), "class"),
    "another source": (lambda t: fitted(t)["skus"][0].update(source="weak"), "source"),
    "another b_hat than the source gives": (lambda t: fitted(t)["skus"][0].update(b_hat=4.125), "b_hat|source"),
    "another margin than the source gives": (lambda t: fitted(t)["skus"][0].update(margin=0.255), "margin|source"),
    "another price range": (lambda t: fitted(t)["departments"][0].update(price_range=[2, 7]), "price_range"),
    "an event column left out": (lambda t: fitted(t)["departments"][0]["effects"]["events"].pop("event SIM_Zone"), "event"),
    "an event column too many in the test stores' file": (lambda t: t.test_params["departments"][1]["effects"]["events"].update({"event SIM_Nowhere": 0.125}), "event"),
    # gaps and doubles. A department has seven weekday effects (fit.py's form of the file)
    "a weekday effect missing": (lambda t: fitted(t)["departments"][0]["effects"]["weekday"].pop(), "weekday"),
    "an eighth weekday effect in the test stores' file": (lambda t: t.test_params["departments"][1]["effects"]["weekday"].append(0.125), "weekday"),
    "an item-store missing": (lambda t: fitted(t)["item_stores"].pop(), "item.store"),
    "an item-store of a test store missing": (lambda t: t.test_params["item_stores"].pop(), "item.store"),
    "the reserve store fitted": (the_reserve_store_fitted, "SIM_C2|reserve|item.store"),  # protocol 3.6
    "an item-store twice": (lambda t: fitted(t)["item_stores"].append(copy.deepcopy(fitted(t)["item_stores"][0])), "item.store"),
    "a window missing in one list of an item-store": (lambda t: fitted(t)["item_stores"][0]["level"].pop(), "level|window"),
    "a window twice": (a_window_twice, "window"),
    "a test window missing": (lambda t: t.test_params["windows"].pop(), "window"),
    # k, env_spec 5.1 with V19
    "a k below the floor": (lambda t: fitted(t)["item_stores"][0].update(k=0.0099), r"\bk\b|dispersion"),
    "a k above the ceiling": (lambda t: fitted(t)["item_stores"][0].update(k=1_000_000.125), r"\bk\b|dispersion"),
    "a k below the floor in the test stores' file": (lambda t: t.test_params["item_stores"][0].update(k=0.0099), r"\bk\b|dispersion"),
    "a k above the ceiling in the test stores' file": (lambda t: t.test_params["item_stores"][0].update(k=1_000_000.125), r"\bk\b|dispersion"),
    # a book lead time of one day and no other: the list of fixed inputs holds for that one (D-0325)
    "a book lead time of two days": (lambda t: K.set_parameter(t, "P38", default={"short": 2, "medium": 1, "non_perishable": 1}), "P38"),
    "a book lead time of three days": (lambda t: K.set_parameter(t, "P38", default={"short": 1, "medium": 1, "non_perishable": 3}), "P38"),
    # storegym.params.load. Without the label in both files the two agree, and only that function can tell
    "a row without its label": (lambda t: K.row_of(t.params, "P39").pop("label"), "P39|label"),
    "a row without its label in both files": (lambda t: [K.row_of(table, "P39").pop("label") for table in (t.params, t.operating)], "P39|label"),
}
READS = {  # the split test's points 3 to 5 (protocol 3.5), on what was read: {what is wrong: (the change, the point that fails, the read by file, purpose and table)}
    "the reserve store read": (lambda t: read_of(fitted(t), "sku_rule", "prices")["stores"].append("SIM_C2"), "3", "params sku_rule prices"),
    "the reserve store read for the test stores' fit": (lambda t: read_of(t.test_params, "test_fit")["stores"].append("SIM_C2"), "3", "test_params test_fit sales"),
    "a test store read for the fit": (lambda t: read_of(fitted(t), "fit")["stores"].append("SIM_C3"), "4", "params fit sales"),
    "a test store's price read for the fit": (lambda t: read_of(fitted(t), "fit", "prices")["stores"].append("SIM_C3"), "4", "params fit prices"),
    "a day after the dev window read for the fit": (lambda t: read_of(fitted(t), "fit").update(last_day=613), "4", "params fit sales"),
    "a day after the last train window read for P22": (lambda t: read_of(fitted(t), "P22").update(last_day=405), "4", "params P22 sales"),
    "a day after the last train window read for the price bounds": (lambda t: read_of(fitted(t), "P19_P20", "prices").update(last_day=405), "4", "params P19_P20 prices"),
    # "only the days of the train windows" (env_spec 15.1, P22), and "on the train windows" (protocol 3.4, items 3 and 4)
    "a day before the first train window read for P22": (lambda t: read_of(fitted(t), "P22").update(first_day=224), "4", "params P22 sales"),
    "a day before the first train window read for the SKU rule's sales": (lambda t: read_of(fitted(t), "sku_rule").update(first_day=224), "45", "params sku_rule sales"),
    # the reference price of the first train day rests on P08's 26 weeks before it, where the kit's own two reads begin
    "a day more than 26 weeks before the first train window read for the SKU rule's prices": (lambda t: read_of(fitted(t), "sku_rule", "prices").update(first_day=42), "5", "params sku_rule prices"),
    "a day more than 26 weeks before the first train window read for the price bounds": (lambda t: read_of(fitted(t), "P19_P20", "prices").update(first_day=42), "4", "params P19_P20 prices"),
    "a test store's sales read for the SKU rule": (lambda t: read_of(fitted(t), "sku_rule")["stores"].append("SIM_C3"), "5", "params sku_rule sales"),
    "a train store read for the test stores' fit": (lambda t: read_of(t.test_params, "test_fit")["stores"].append("SIM_C1"), "4", "test_params test_fit sales"),
    "the test stores' read in the parameter file": (lambda t: fitted(t)["inputs"].append(copy.deepcopy(read_of(t.test_params, "test_fit"))), "4", "params test_fit sales"),
    "a read for another purpose": (lambda t: fitted(t)["inputs"].append({**read_of(fitted(t), "fit"), "purpose": "an extra read"}), "4", "params an extra read sales"),
    "a read for another purpose in the test stores' file": (lambda t: t.test_params["inputs"].append({**read_of(t.test_params, "test_fit"), "purpose": "an extra read"}), "4", "test_params an extra read sales"),
    "no read for P22": (lambda t: fitted(t)["inputs"].remove(read_of(fitted(t), "P22")), "4", "params P22 sales"),
    "no read for the test stores' fit": (lambda t: t.test_params.update(inputs=[]), "4", "test_params test_fit sales"),
}
CASES |= {name: (change, (rf"split test.*point [{point}]\b", rf"\b{read.replace(' ', r'\W+')}\b")) for name, (change, point, read) in READS.items()}  # D-0337: it names the read


@pytest.mark.parametrize("fault", CASES)
def test_the_generator_refuses(tmp_path, fault):
    t = K.tables(K.TINY)
    change, says = CASES[fault]
    change(t)
    done = K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated"))
    refused(done, tmp_path / "out", says, t)


@pytest.mark.parametrize("fault", [f for f in CASES if not f.startswith("a row without its label")])  # main alone asks params.load
def test_build_refuses_with_a_value_error(tmp_path, fault):
    """2.7 and 2.8: build is the function, and main turns its ValueError into the exit status."""
    t = K.tables(K.TINY)
    CASES[fault][0](t)
    K.gen()
    with pytest.raises(ValueError):
        K.build(tmp_path, t)


@pytest.mark.parametrize("change", [lambda row: row.update(k=0.0099), lambda row: row.update(state="BB"), lambda row: row["level"].pop(), lambda row: row["list_price_cents"].pop()],
                         ids=["k", "state", "level", "list_price_cents"])
def test_a_fault_in_the_test_stores_fit_is_told_without_its_item(tmp_path, change):
    """V6: the message says "which world or fit, which field and which rule". So it is the same one for the first item-store,
    for the last and for all of them, and tells neither whose the fault is nor how many have it."""
    said = set()
    for rows in (slice(0, 1), slice(-1, None), slice(None)):
        t = K.tables(K.TINY)
        for row in t.test_params["item_stores"][rows]:
            change(row)
        done = K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated"))
        refused(done, tmp_path / "out", "test_params", t)
        said.add(done.text)
    assert len(said) == 1, said


# ---------------------------------------------------------------- the command's own checks
def test_simulated_files_need_the_word_on_the_command_line_and_study_files_must_not_have_it(tmp_path):
    t = K.tables(K.TINY)
    refused(K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out")), tmp_path / "out", "simulated", t)
    t.params["data_origin"] = t.test_params["data_origin"] = FITTED
    refused(K.command(*K.argv(K.write(tmp_path / "in 2", t), tmp_path / "out", "--simulated")), tmp_path / "out", "simulated", t)


@pytest.mark.parametrize("name", ["index.json", ".hidden"])
def test_a_folder_that_holds_a_file_is_refused(tmp_path, name):
    t, out = K.tables(K.TINY), tmp_path / "out"
    out.mkdir()
    (out / name).write_text("mine")
    done = K.command(*K.argv(K.write(tmp_path / "in", t), out, "--simulated"))
    assert done.status == 2 and "empty" in done.text and [(p.name, p.read_text()) for p in out.iterdir()] == [(name, "mine")]


def test_two_parameter_files_that_are_no_pair_are_refused(tmp_path):
    """2.4: a test stores' file that another run of the fit wrote, or one that does not say which run."""
    t = K.tables(K.TINY)
    folder = K.write(tmp_path / "in", t)
    theirs = json.loads((folder / K.NAMES["test_params"]).read_text())
    for change in ({"parameters_sha256": "0" * 64}, {"parameters_sha256": None}):
        (folder / K.NAMES["test_params"]).write_text(json.dumps({**theirs, **change}))
        refused(K.command(*K.argv(folder, tmp_path / "out", "--simulated")), tmp_path / "out", "parameters_sha256|pair", t)


def test_another_calendar_file_than_the_fits_is_refused(tmp_path):
    """One SNAP day differs, on a day that no world shows. Everything else about the file is right."""
    t = K.tables(K.TINY)
    folder = K.write(tmp_path / "in", t)
    lines = (folder / K.NAMES["calendar"]).read_text().splitlines()
    lines[3] = lines[3][:-1] + str(1 - int(lines[3][-1]))
    (folder / K.NAMES["calendar"]).write_text("\n".join(lines) + "\n")
    refused(K.command(*K.argv(folder, tmp_path / "out", "--simulated")), tmp_path / "out", "calendar", t)


def test_a_parameter_file_that_names_no_calendar_is_refused(tmp_path):
    """Nobody could tell then whether it is the one that the fit read."""
    t = K.tables(K.TINY)
    folder = K.write(tmp_path / "in", t)
    params, theirs = folder / K.NAMES["params"], folder / K.NAMES["test_params"]
    before, table = K.sha256(params), json.loads(params.read_text())
    del table["fitted"]["calendar_sha256"]
    params.write_text(json.dumps(table))
    theirs.write_text(theirs.read_text().replace(before, K.sha256(params)))
    refused(K.command(*K.argv(folder, tmp_path / "out", "--simulated")), tmp_path / "out", "calendar", t)


@pytest.mark.parametrize("change", [lambda text: text.replace("{", '{"note": NaN,', 1), lambda text: text.replace("{", '{"note": -Infinity,', 1), lambda text: text[:-20]],
                         ids=["not a number", "infinity", "cut short"])
@pytest.mark.parametrize("name", ["params", "test_params", "operating"])
def test_an_input_that_is_no_json_is_refused_by_its_name(tmp_path, name, change):
    """D-0323: a refusal that was foreseen. The entry stands where nothing else reads it, and the two files still name each
    other, so that nothing but the text is wrong."""
    t = K.tables(K.TINY)
    folder = K.write(tmp_path / "in", t)
    path, theirs = folder / K.NAMES[name], folder / K.NAMES["test_params"]
    before = K.sha256(path)
    path.write_text(change(path.read_text()))
    theirs.write_text(theirs.read_text().replace(before, K.sha256(path)))
    refused(K.command(*K.argv(folder, tmp_path / "out", "--simulated")), tmp_path / "out", rf"\b{name}", t)


@pytest.mark.parametrize("function, other, says", [("world_key", lambda *a, **k: 7, "key"), ("world_id", lambda store, first_day, draw: f"{store}-{first_day}-1", r"world_id|\bID\b|\bid\b")])
def test_two_base_worlds_with_one_key_or_one_id_are_refused(tmp_path, monkeypatch, function, other, says):
    """env_spec 13. A clash cannot be made from outside, so the generator's own function is replaced."""
    monkeypatch.setattr(K.gen(), function, other)
    refused_without_a_number(tmp_path, says, K.tables(K.TINY))


@pytest.mark.parametrize("which", ["elasticity", "level"])
def test_a_draw_on_its_limit_is_refused(tmp_path, monkeypatch, which):
    """Protocol 3.5, point 6: strictly inside. The shared function never gives such a draw, so it is replaced."""
    from analysis.calibration import rules
    real, limit = rules.log_ratio, rules.LIMITS[which]

    def on_the_limit(*args, **named):
        x = np.array(real(*args, **named), dtype=float)
        if inspect.signature(real).bind(*args, **named).arguments["limit"] == limit:
            x.flat[0] = limit
        return x
    replace(monkeypatch, rules, "log_ratio", on_the_limit)
    refused_without_a_number(tmp_path, "limit|spread|split", K.tables(K.TINY))


# ---------------------------------------------------------------- faults of the generator itself (3.5's split test, 2.6, V1)
# No input can bring these about, since the files are held to the shared functions first. So one of the functions that the
# interface names is replaced, and the files agree with what it gives; or base_worlds makes a wrong world from right inputs.
# The split test then has to ask what was made, and no plan.
def replace(monkeypatch, module, name, other):
    """In its module, and among the generator's own names in case it took it from there."""
    for place in (module, K.gen()):
        monkeypatch.setattr(place, name, other, raising=False)


def a_store_in_two_roles(states, real=m5.split_stores) -> dict:
    """SIM_C3 as a train-and-dev store too. The roles then bless both of its worlds, so only their days can tell."""
    found = real(states)
    return {**found, "train_dev": sorted([*found["train_dev"], *found["test"]])}


def sold_at(table, store) -> None:
    for row in table["item_stores"]:
        row["store"] = store


def the_dev_window_starts_on(first_day):
    def change(read):
        read["params"]["fitted"]["windows"][-1].update(first_day=first_day, last_day=first_day + 179, start_date=K.date_of(first_day).isoformat())
    return change


def the_sealed_worlds_at_an_open_store(read):
    sold_at(read["test_params"], "SIM_C1")
    read["roles"]["test"] = ["SIM_C1"]


def the_open_worlds_at_a_test_store(read):
    sold_at(read["params"]["fitted"], "SIM_C3")
    read["roles"]["train_dev"] = ["SIM_C3"]


def a_draw_beyond_its_limit(made):
    skus, r = made["test"][1].world["skus"], 1.0001 * 3 ** (1 / 3)
    skus["elasticity"][0] *= r / skus["draw_r"][0]
    skus["draw_r"][0] = r


def a_level_beyond_its_limit(made):
    """The level's draw stands in no field of its own, but every day of log_base has it: it is what is left of a day once
    env_spec 5.1's log mean is taken away, which comes from the store's own fit without the key. That rest lies strictly
    within ln(2)/3 of zero, so two limits more bring it beyond, wherever it lies."""
    for day in made["dev"][0].world["skus"]["log_base"]:
        day[1] += 2 * K.LIMIT["level"]


def one_number_changed(split, n, field, by):
    """In one world that is made, at its first SKU."""
    def change(made):
        made[split][n].world["skus"][field][0] += by
    return change


def two_days_of_a_level_changed(made):
    """By steps that cancel out, as those of a mixed-up calendar may."""
    log_base = made["test"][0].world["skus"]["log_base"]
    log_base[100][0] += 0.01
    log_base[101][0] -= 0.01


def the_costs_of_the_other_fit(made):
    """Each lies below the right list price beside it, so the loader has nothing against that world (V20)."""
    world = made["test"][0].world
    world["skus"]["unit_cost"] = list(made["dev"][0].world["skus"]["unit_cost"])
    storegym.world.check_world(world)


FAULTS = {  # {what is wrong: (the set, the point, the worlds that it is wrong of, what base_worlds is given, what becomes of its worlds)}
    "the sealed worlds stand at a train-and-dev store": (K.TINY, 1, {"SIM_C1-641-1", "SIM_C1-641-2", "SIM_C1-821-1", "SIM_C1-821-2"}, the_sealed_worlds_at_an_open_store, None),
    "the open worlds stand at a test store": (K.TINY, 1, {"SIM_C3-225-1", "SIM_C3-433-1"}, the_open_worlds_at_a_test_store, None),
    # the family says who may load a world (env_spec 14.7): as a dev world, a sealed one would load in any run
    "a sealed world has the family dev": (K.TINY, 1, {"SIM_C3-821-1"}, None, lambda made: made["test"][2].world.update(family="dev")),
    "an open world has the family test": (K.TINY, 1, {"SIM_C1-433-1"}, None, lambda made: made["dev"][0].world.update(family="test")),
    # no single world has these four, since it takes two windows to lie wrong
    "an open and a sealed world of one store share a day": (K.TINY, 1, None, the_dev_window_starts_on(462), None),  # 641, the first test day
    "the dev worlds start 28 days early": (K.TINY, 2, None, the_dev_window_starts_on(405), None),
    "a train world has the family dev": (K.FULL, 2, None, None, lambda made: made["train"][0].world.update(family="dev")),
    "a train window has the family dev": (K.TINY, 2, None, None, lambda made: made["train"][0].world.update(family="dev")),  # its one train world
    "a dev world starts 28 days before the day in its ID": (K.TINY, 2, {"SIM_C1-433-1"}, None, lambda made: made["dev"][0].world.update(start_date=K.date_of(405).isoformat())),
    # what a world has from its store's fit, one thing at a time (D-0337); the unit cost follows from the list price (prof-stats r2)
    "a list price that is not the store's": (K.TINY, 4, {"SIM_C3-641-1"}, None, one_number_changed("test", 0, "list_price", 0.1)),
    "the unit costs of the other fit beside the right list prices": (K.TINY, 4, {"SIM_C3-641-1"}, None, the_costs_of_the_other_fit),
    "a dispersion that is not the store's": (K.TINY, 4, {"SIM_C3-821-2"}, None, one_number_changed("test", 3, "dispersion", 0.5)),
    "a zero share that is not the store's": (K.TINY, 4, {"SIM_C1-225-1"}, None, one_number_changed("train", 0, "zero_share", 0.125)),
    "a demand level that is not the store's on two days": (K.TINY, 4, {"SIM_C3-641-1"}, None, two_days_of_a_level_changed),
    "a draw_r that is not the elasticity's": (K.TINY, 6, {"SIM_C3-641-2"}, None, one_number_changed("test", 1, "draw_r", 0.01)),
    "a draw_r lies beyond its limit": (K.TINY, 6, {"SIM_C3-641-2"}, None, a_draw_beyond_its_limit),
    "a level's part of log_base lies beyond its limit": (K.TINY, 6, {"SIM_C1-433-1"}, None, a_level_beyond_its_limit),
}


def base_worlds_with(monkeypatch, before=None, after=None) -> None:
    """The generator's base_worlds makes its worlds from changed copies of what it is given, or they are changed once they are
    made. The rest of the generator keeps the right inputs."""
    gen = K.gen()
    real = gen.base_worlds

    def faulty(*args, **named):
        given = inspect.signature(real).bind(*args, **named).arguments
        if before:
            given = given | {name: copy.deepcopy(given[name]) for name in ("params", "test_params", "roles")}
            before(given)
        made = real(**given)
        if after:
            after(made)
        return made
    monkeypatch.setattr(gen, "base_worlds", faulty)


@pytest.mark.parametrize("fault", FAULTS)
def test_the_split_test_sees_what_stands_in_the_worlds(tmp_path, monkeypatch, fault):
    """Protocol 3.5: "a unit test over the world configurations". Its points 1, 2 and 6 are asked of the worlds themselves: the
    store in the ID, the family, start_date and T, draw_r and log_base (prof-stats r1, blocking), and so is point 4's part on
    the numbers that a world has from its store's fit (D-0337). The inputs are right in every case, so a plan cannot show the
    fault. The reads have their cases above, and point 1's two others on keys and places and point 3's on worlds stand below.
    The refusal names every world that breaks the point and no other, with a base world for those that were moved from it
    (D-0337): nobody may open a sealed one to look for the fault."""
    shape, point, worlds, before, after = FAULTS[fault]
    t = K.tables(shape)
    if point == 1 and "share a day" in fault:
        replace(monkeypatch, m5, "split_stores", a_store_in_two_roles)
        fitted(t)["item_stores"] += [{**copy.deepcopy(r), "store": "SIM_C3"} for r in fitted(t)["item_stores"]]
    base_worlds_with(monkeypatch, before, after)
    said = refused_without_a_number(tmp_path, rf"split test.*point {point}\b", t)
    assert worlds in (None, set(re.findall(r"SIM_\w+-\d+-\d(?:\.\w+)*", said))), said


NUMBERS = ("list_price_cents", "level", "level_se", "trend", "k", "zero_share")  # an item-store's own (protocol 3.5, L2)


def item_stores_of_the_other_fit(to, source) -> None:
    theirs = {row["item"]: row for row in source["item_stores"]}
    for row in to["item_stores"]:
        row.update({key: copy.deepcopy(theirs[row["item"]][key]) for key in NUMBERS})


def effects_of_the_other_fit(to, source) -> None:
    for mine, theirs in zip(to["departments"], source["departments"], strict=True):
        mine["effects"] = copy.deepcopy(theirs["effects"])


@pytest.mark.parametrize("mix_up", [item_stores_of_the_other_fit, effects_of_the_other_fit])
@pytest.mark.parametrize("side", ["open", "sealed"])
def test_a_world_with_the_other_fits_numbers_is_refused(tmp_path, monkeypatch, side, mix_up):
    """L1 and L2: a train or dev world holds no number that was fitted on a test store, and a test world's own numbers come from
    its own store. No reader of a world would see such a mix-up. The rows of the two files show it: prices, dispersion and
    zero share by item and store, and as above what is left of log_base, which has to be one number for all days. The message
    names a world and point 4, so that no other rule's refusal passes here (prof-stats r2)."""
    def swapped(given):
        main, theirs = given["params"]["fitted"], given["test_params"]
        mix_up(*((main, theirs) if side == "open" else (theirs, main)))
    base_worlds_with(monkeypatch, swapped)
    refused_without_a_number(tmp_path, ({"open": r"SIM_C1-(225|433)-1\b", "sealed": r"SIM_C3-(641|821)-[12]\b"}[side], r"split test.*point 4\b"), K.tables(K.TINY))


def test_a_moved_world_with_a_key_of_its_own_is_refused(tmp_path, monkeypatch):
    """Point 1 on the draws, with V4: a sealed world keeps its test world's key."""
    real = storegym.world.moved
    replace(monkeypatch, storegym.world, "moved", lambda world, name, **change: {**real(world, name, **change), "world_key": world["world_key"] + (name == "s_b.up1")})
    refused_without_a_number(tmp_path, "key", K.tables(K.TINY))


def test_a_sealed_world_of_an_open_store_and_window_is_refused(tmp_path, monkeypatch, tiny):
    """Point 1 on the places: here one level's worlds are made from a train world, whose key they rightly keep."""
    real, train = storegym.world.moved, tiny.pairs("open/train")[0][1]
    replace(monkeypatch, storegym.world, "moved", lambda world, name, **change: real(train if name == "s_b.up1" else world, name, **change))
    t = K.tables(K.TINY)
    refused(K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated")), tmp_path / "out", "store and window|store-window", t)


def test_windows_without_protocol_3_3s_gaps_are_refused(tmp_path, monkeypatch):
    """Point 2. The dev window lies one day late, 27 days before the first test window."""
    real = m5.windows

    def a_day_late(T):
        found = real(T)
        return {**found, "dev": tuple(day + 1 for day in found["dev"])}
    replace(monkeypatch, m5, "windows", a_day_late)
    t = K.tables(K.TINY)
    fitted(t)["windows"][1].update(first_day=434, last_day=613, start_date=K.date_of(434).isoformat())
    refused_without_a_number(tmp_path, "gap", t)


def test_a_world_of_the_reserve_store_is_refused(tmp_path, monkeypatch):
    """Point 3 on the worlds. No read names the store here."""
    real = m5.split_stores

    def among_the_others(states):
        found = real(states)
        return {**found, "train_dev": sorted([*found["train_dev"], found["reserve"]])}
    replace(monkeypatch, m5, "split_stores", among_the_others)
    t = K.tables(K.TINY)
    the_reserve_store_fitted(t)
    refused_without_a_number(tmp_path, "SIM_C2|reserve", t)


@pytest.mark.parametrize("split, world_id", [("dev", "SIM_C1-433-1"), ("test", "SIM_C3-821-2")])
def test_a_fixed_input_that_moves_in_one_base_world_stops_the_run(tmp_path, monkeypatch, split, world_id):
    """2.6 and protocol 10.10: the list is compared with every base world, a sealed one too. Nobody may open that one to look
    for the fault, so the message names the field beside the world, as V5 asks (integrity-auditor r1, minor), "but no value"."""
    base_worlds_with(monkeypatch, after=lambda made: next(b.world for b in made[split] if b.world["world_id"] == world_id).update(order_fee=0.4375))
    said = refused_without_a_number(tmp_path, (world_id, "order_fee"), K.tables(K.TINY))
    assert "0.4375" not in said, said


# ---------------------------------------------------------------- after the writing (V5)
def test_every_refused_world_is_named_and_there_is_no_index(tmp_path, monkeypatch):
    """The run goes on to the last file, names each refusal and leaves the files where they are."""
    K.gen()
    refuses, asked = {"SIM_C3-641-1.s_c.up3", "SIM_C1-433-1"}, []

    def check_world(world):
        asked.append(world["world_id"])
        if world["world_id"] in refuses:
            raise ValueError(f"world {world['world_id']}: skus.dispersion: a rule")
    monkeypatch.setattr(storegym.world, "check_world", check_world)
    t, out = K.tables(K.TINY), tmp_path / "out"
    done = K.command(*K.argv(K.write(tmp_path / "in", t), out, "--simulated"))
    assert done.status == 1 and all(name in done.text for name in refuses) and "skus.dispersion" in done.text, done.text
    assert len(set(asked)) == 146 and len(list(out.rglob("SIM_*.json"))) == 146
    assert not (out / "index.json").exists() and (out / ".gitignore").exists()


def test_a_file_whose_name_is_not_the_id_inside_it_is_refused(tmp_path, monkeypatch):
    """V1. Two worlds lie under each other's names, and each file reads back as it was built."""
    gen = K.gen()
    real, (one, two) = gen.build, (f"sealed/test/SIM_C3-641-{draw}.json" for draw in (1, 2))

    def exchanged(*args, **named):
        built = real(*args, **named)
        built.worlds[one], built.worlds[two] = built.worlds[two], built.worlds[one]
        return built
    monkeypatch.setattr(gen, "build", exchanged)
    out = tmp_path / "out"
    done = K.command(*K.argv(K.write(tmp_path / "in", K.tables(K.TINY)), out, "--simulated"))
    assert done.status == 1 and one in done.text and two in done.text and not (out / "index.json").exists(), done.text


def test_a_file_that_does_not_read_back_as_it_was_built_is_refused(tmp_path, monkeypatch):
    """The other files are changed on the disk while the first is being checked: 2.2 writes them all first (step 2), and then
    reads and checks one after the other (step 3)."""
    K.gen()
    t, out, changed = K.tables(K.TINY), tmp_path / "out", []

    def check_world(world):
        if not changed:
            for path in out.rglob("SIM_*.json"):
                if path.stem != world["world_id"]:
                    text = path.read_text()
                    path.write_text(text.replace('"d_cap": 21', '"d_cap": 22', 1))
                    changed.append(path.stem)
    monkeypatch.setattr(storegym.world, "check_world", check_world)
    done = K.command(*K.argv(K.write(tmp_path / "in", t), out, "--simulated"))
    assert len(changed) == 145 and done.status == 1 and all(name in done.text for name in ("SIM_C3-821-2.P45", "SIM_C3-641-1")), done.text
    assert not (out / "index.json").exists()
