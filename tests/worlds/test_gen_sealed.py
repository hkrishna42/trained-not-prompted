"""What a changed input may move and what it may not: protocol 3.5's L2 and L3 with V6, and V11's rule on a second writing.
A number of a test store reaches the sealed folder only. In the index it changes hashes, and in the output nothing else."""
import json
import re

import pytest
import worldkit as K

HASHES = ("sha256", "content_sha256")


def written(folder, t) -> tuple:
    """(what the command printed, {file: its bytes}, the index) of these tables."""
    K.gen()
    out = folder / "out"
    done = K.command(*K.argv(K.write(folder / "in", t), out, "--simulated"))
    assert done.status == 0, done.text
    files = {p.relative_to(out).as_posix(): p.read_bytes() for p in out.rglob("*") if p.is_file()}
    return done.text, files, json.loads(files["index.json"])


def changed_worlds(one: dict, two: dict) -> set[str]:
    """The worlds whose lines differ in two indexes. They may differ in the two hashes alone."""
    assert len(one["worlds"]) == len(two["worlds"])
    out = set()
    for a, b in zip(one["worlds"], two["worlds"], strict=True):
        assert {k: v for k, v in a.items() if k not in HASHES} == {k: v for k, v in b.items() if k not in HASHES}
        if a != b:
            assert all(a[k] != b[k] for k in HASHES)
            out.add(a["world_id"])
    return out


def rest_of(index: dict, *without) -> dict:
    """The index but for its worlds and these hashes of files."""
    return {**{k: v for k, v in index.items() if k != "worlds"}, **{part: {k: v for k, v in index[part].items() if k not in without} for part in ("inputs", "records")}}


def everything_moved(t):
    """Every kind of number that the test stores' file has, in every place."""
    for row in t.test_params["item_stores"]:
        row.update(trend=row["trend"] + 0.0375, k_hat=row["k_hat"] * 1.25, k=max(row["k_hat"] * 1.25, 0.01), level=[x + 0.0625 for x in row["level"]], level_se=[x * 1.125 for x in row["level_se"]],
                   list_price_cents=[x + 10 for x in row["list_price_cents"]])
    for d in t.test_params["departments"]:
        effects = d["effects"]
        effects.update(weekday=[x * 1.5 for x in effects["weekday"]], snap=effects["snap"] + 0.0625, season=[[a + 0.0125, b - 0.0125] for a, b in effects["season"]],
                       events={k: x + 0.0375 for k, x in effects["events"].items()})


def test_a_test_stores_numbers_change_no_byte_of_an_open_file(tmp_path, tiny):
    """L2. Of the index only the hashes of the sealed files and of their source change."""
    assert tiny.index
    t = K.tables(K.TINY)
    everything_moved(t)
    text, files, index = written(tmp_path, t)
    ours = {name for name in files if not name.startswith("sealed/") and name != "index.json"}
    assert {"open/record.json", K.ARMS, "open/train/SIM_C1-225-1.json", "open/dev/SIM_C1-433-1.json"} <= ours
    assert not [name for name in ours if files[name] != (tiny.out / name).read_bytes()]
    assert changed_worlds(tiny.index, index) == {e["world_id"] for e in index["worlds"] if e["path"].startswith("sealed/")}
    assert rest_of(index, "test_params", "sealed") == rest_of(tiny.index, "test_params", "sealed")
    without = lambda line: [word for word in line.split() if len(word.strip('",:')) != 64]
    assert [without(line) for line in text.replace(str(tmp_path), "").splitlines()] == [without(line) for line in tiny.done.text.replace(str(tiny.folder), "").splitlines()]


@pytest.mark.parametrize("store, window, moved", [("SIM_C1", 0, "SIM_C1-225"), ("SIM_C1", 1, "SIM_C1-433"), ("SIM_C3", 0, "SIM_C3-641")])
def test_the_lines_that_differ_are_those_of_the_worlds_that_changed(tmp_path, tiny, store, window, moved):
    """V11: a diff of two indexes names every world that changed. Here one demand level of one item-store and window."""
    assert tiny.index
    t = K.tables(K.TINY)
    row = next(r for table in (t.params["fitted"], t.test_params) for r in table["item_stores"] if r["store"] == store)
    row["level"][window] += 0.0625
    index = written(tmp_path, t)[2]
    assert changed_worlds(tiny.index, index) == {e["world_id"] for e in index["worlds"] if e["world_id"].startswith(f"{moved}-")}


@pytest.mark.parametrize("which", ["elasticity", "level"])
def test_under_a_narrower_limit_the_ids_and_keys_stay_and_the_draws_change(tmp_path, monkeypatch, tiny, which):
    """V11. rules.LIMITS is the one copy of protocol 3.5's limits, for the draws, the record and the split test alike."""
    from analysis.calibration import rules
    assert tiny.index
    limit = 0.75 * rules.LIMITS[which]
    monkeypatch.setitem(rules.LIMITS, which, limit)
    built = K.build(tmp_path, K.tables(K.TINY))
    assert set(built.worlds) == set(tiny.worlds) and all(w["world_key"] == tiny.worlds[path]["world_key"] for path, w in built.worlds.items())
    assert built.open_record["limits"] == pytest.approx({**K.LIMIT, which: limit}, rel=1e-12)
    drawn = [x.source in ("data", "weak") for x in K.TINY.skus]
    old, new = ([d for record in records for d in record["draws"].items()] for records in ((tiny.open_record, tiny.sealed_record), (built.open_record, built.sealed_record)))
    assert len(old) == len(new) == 6
    for (world_id, a), (same_id, b) in zip(sorted(old, key=lambda x: x[0]), sorted(new, key=lambda x: x[0]), strict=True):
        assert world_id == same_id and [a[k] for k in ("z_dept", "e_sku", "z_level", "e_level")] == [b[k] for k in ("z_dept", "e_sku", "z_level", "e_level")]
        r, level = ([x != y for x, y in zip(a[k], b[k], strict=True)] for k in ("log_r", "log_level_ratio"))
        assert (r, level) == ((drawn, [False] * 5) if which == "elasticity" else ([False] * 5, [True] * 5))
        assert max(map(abs, b["log_r" if which == "elasticity" else "log_level_ratio"])) < limit


def test_what_only_a_test_window_shows_is_not_told_in_the_open(tmp_path, tiny):
    """The integrity-auditor's N6 on the interface. In TINY one event column is 1 on a day of a test window alone. Here that
    day moves to one that no window shows, and the open record and the arms' file stay as they are."""
    assert tiny.index
    t = K.tables(K.TINY)
    day, other = t.calendar[760 - 1], t.calendar[630 - 1]
    assert day["event_type_1"] == "SIM_Quarter" and not other["event_type_1"]
    for key in ("event_name_1", "event_type_1"):
        day[key], other[key] = other[key], day[key]
    files = written(tmp_path, t)[1]
    for name in ("open/record.json", K.ARMS):
        assert files[name] == (tiny.out / name).read_bytes()
    assert tiny.sealed_record["not_constant_here"] and not json.loads(files["sealed/record.json"])["not_constant_here"]


# ---------------------------------------------------------------- values that are none
@pytest.mark.parametrize("place", [("item_stores", 0, "level", 0), ("item_stores", 1, "k"), ("item_stores", 2, "level_se", 1), ("item_stores", 3, "trend"), ("departments", 0, "effects", "snap")],
                         ids=lambda p: str(p[2] if p[0] == "item_stores" else p[3]))
def test_a_value_that_is_no_number_is_not_repeated(tmp_path, place):
    """V6: Python's own error would quote it ("could not convert string to float: ...")."""
    t = K.tables(K.TINY)
    x = t.test_params
    for step in place[:-1]:
        x = x[step]
    x[place[-1]] = "7.7177x"
    done = K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated"))
    assert done.status not in (0, None) and "7.7177" not in done.text and not (tmp_path / "out" / "index.json").exists(), done.text


def test_a_refused_world_of_a_test_store_is_named_without_its_numbers(tmp_path):
    """V6: which world, which field and which rule. No rule of 2.8 on the inputs is about a list price below zero, so the
    refusal can come from build or, once the files are written, from check_world. The unit cost follows from the price."""
    t = K.tables(K.TINY)
    t.test_params["item_stores"][0]["list_price_cents"][0] = -7717
    done = K.command(*K.argv(K.write(tmp_path / "in", t), tmp_path / "out", "--simulated"))
    assert done.status in (1, 2) and "SIM_C3" in done.text and re.search("list_price|unit_cost", done.text), done.text
    assert not re.search(r"77\.?17", done.text) and not K.fitted_shown(t, done.text) and not (tmp_path / "out" / "index.json").exists()
