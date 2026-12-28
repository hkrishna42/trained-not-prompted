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

import storegym.world


def refused(done, out, says: str, tables) -> None:
    assert done.status == 2, done.text
    assert re.search(says, done.text), done.text
    assert not K.fitted_shown(tables, done.text) and tables.secret not in done.text, done.text
    assert not out.exists() or not list(out.iterdir())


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
    # what the shared functions give for the same inputs
    "a store in another state": (lambda t: fitted(t)["stores"].update(SIM_C2="BB"), "store"),
    "a window at another place": (a_window_moved, "window"),
    "two SKUs at each other's positions": (positions_swapped, "sku|position|item"),
    "another shelf-life class": (lambda t: fitted(t)["skus"][0].update(shelf_class="medium"), "class"),
    "another source": (lambda t: fitted(t)["skus"][0].update(source="weak"), "source"),
    "another b_hat than the source gives": (lambda t: fitted(t)["skus"][0].update(b_hat=4.125), "b_hat|source"),
    "another margin than the source gives": (lambda t: fitted(t)["skus"][0].update(margin=0.255), "margin|source"),
    "another price range": (lambda t: fitted(t)["departments"][0].update(price_range=[2, 7]), "price_range"),
    "an event column left out": (lambda t: fitted(t)["departments"][0]["effects"]["events"].pop("event SIM_Zone"), "event"),
    "an event column too many in the test stores' file": (lambda t: t.test_params["departments"][1]["effects"]["events"].update({"event SIM_Nowhere": 0.125}), "event"),
    # gaps and doubles
    "an item-store missing": (lambda t: fitted(t)["item_stores"].pop(), "item.store"),
    "an item-store of a test store missing": (lambda t: t.test_params["item_stores"].pop(), "item.store"),
    "an item-store twice": (lambda t: fitted(t)["item_stores"].append(copy.deepcopy(fitted(t)["item_stores"][0])), "item.store"),
    "a window missing in one list of an item-store": (lambda t: fitted(t)["item_stores"][0]["level"].pop(), "level|window"),
    "a window twice": (a_window_twice, "window"),
    "a test window missing": (lambda t: t.test_params["windows"].pop(), "window"),
    # k, env_spec 5.1 with V19
    "a k below the floor": (lambda t: fitted(t)["item_stores"][0].update(k=0.0099), r"\bk\b|dispersion"),
    "a k above the ceiling": (lambda t: fitted(t)["item_stores"][0].update(k=1_000_000.125), r"\bk\b|dispersion"),
    "a k below the floor in the test stores' file": (lambda t: t.test_params["item_stores"][0].update(k=0.0099), r"\bk\b|dispersion"),
    "a k above the ceiling in the test stores' file": (lambda t: t.test_params["item_stores"][0].update(k=1_000_000.125), r"\bk\b|dispersion"),
    # storegym.params.load
    "a row without its label": (lambda t: K.row_of(t.params, "P39").pop("label"), "P39|label"),
}
READS = {  # the split test's points 3 to 5 (protocol 3.5), on what was read
    "the reserve store fitted": (the_reserve_store_fitted, "SIM_C2|reserve|item.store"),
    "the reserve store read": (lambda t: read_of(fitted(t), "sku_rule", "prices")["stores"].append("SIM_C2"), "SIM_C2|reserve|sku_rule"),
    "the reserve store read for the test stores' fit": (lambda t: read_of(t.test_params, "test_fit")["stores"].append("SIM_C2"), "SIM_C2|reserve|test_fit"),
    "a test store read for the fit": (lambda t: read_of(fitted(t), "fit")["stores"].append("SIM_C3"), "fit"),
    "a test store's price read for the fit": (lambda t: read_of(fitted(t), "fit", "prices")["stores"].append("SIM_C3"), "fit"),
    "a day after the dev window read for the fit": (lambda t: read_of(fitted(t), "fit").update(last_day=613), "fit"),
    "a day after the last train window read for P22": (lambda t: read_of(fitted(t), "P22").update(last_day=405), "P22"),
    "a day after the last train window read for the price bounds": (lambda t: read_of(fitted(t), "P19_P20", "prices").update(last_day=405), "P19_P20"),
    "a test store's sales read for the SKU rule": (lambda t: read_of(fitted(t), "sku_rule")["stores"].append("SIM_C3"), "sku_rule"),
    "a train store read for the test stores' fit": (lambda t: read_of(t.test_params, "test_fit")["stores"].append("SIM_C1"), "test_fit"),
    "the test stores' read in the parameter file": (lambda t: fitted(t)["inputs"].append(copy.deepcopy(read_of(t.test_params, "test_fit"))), "test_fit"),
    "a read for another purpose": (lambda t: fitted(t)["inputs"].append({**read_of(fitted(t), "fit"), "purpose": "an extra read"}), "purpose|an extra read"),
    "a read for another purpose in the test stores' file": (lambda t: t.test_params["inputs"].append({**read_of(t.test_params, "test_fit"), "purpose": "an extra read"}), "purpose|an extra read"),
    "no read for P22": (lambda t: fitted(t)["inputs"].remove(read_of(fitted(t), "P22")), "P22"),
    "no read for the test stores' fit": (lambda t: t.test_params.update(inputs=[]), "test_fit"),
}
CASES |= {name: (change, f"{says}|inputs|split") for name, (change, says) in READS.items()}  # or the field of the reads, or the split test, which is the rule


@pytest.mark.parametrize("fault", CASES)
def test_the_generator_refuses(tmp_path, fault):
    t = K.tables(K.TINY)
    change, says = CASES[fault]
    change(t)
    done = K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated"))
    refused(done, tmp_path / "out", says, t)


@pytest.mark.parametrize("fault", [f for f in CASES if f != "a row without its label"])  # main alone asks params.load
def test_build_refuses_with_a_value_error(tmp_path, fault):
    """2.7 and 2.8: build is the function, and main turns its ValueError into the exit status."""
    t = K.tables(K.TINY)
    CASES[fault][0](t)
    K.gen()
    with pytest.raises(ValueError):
        K.build(tmp_path, t)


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


@pytest.mark.parametrize("function, other, says", [("world_key", lambda *a, **k: 7, "key"), ("world_id", lambda store, first_day, draw: f"{store}-{first_day}-1", r"world_id|\bID\b|\bid\b")])
def test_two_base_worlds_with_one_key_or_one_id_are_refused(tmp_path, monkeypatch, function, other, says):
    """env_spec 13. A clash cannot be made from outside, so the generator's own function is replaced."""
    monkeypatch.setattr(K.gen(), function, other)
    t = K.tables(K.TINY)
    refused(K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated")), tmp_path / "out", says, t)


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
    for module in (rules, K.gen()):
        monkeypatch.setattr(module, "log_ratio", on_the_limit, raising=False)
    t = K.tables(K.TINY)
    refused(K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated")), tmp_path / "out", "limit|spread|split", t)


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
