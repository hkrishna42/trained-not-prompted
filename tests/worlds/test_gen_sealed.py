"""What a changed input may move and what it may not: protocol 3.5's L2 and L3 with V6, D-0307 on what git takes, and V11's rule
on a second writing. A number of a test store reaches the sealed folder only. In the index it changes hashes, and in the output
nothing else."""
import dataclasses
import json
import re

import pytest
import worldkit as K

HASHES = ("sha256", "content_sha256")


def written(folder, t) -> tuple:
    """(what the command printed, {file: its bytes}, the index) of these tables."""
    K.gen()
    out = folder / "out"
    done = K.command(*K.argv(K.write(folder / "inputs", t), out, "--simulated"))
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


ZERO_INFLATED = dataclasses.replace(K.TINY, spec={**K.TINY.spec, "zero_inflated": True})  # so that the zero shares are numbers too
PRINTED, RESULT = "what the command printed", "result.json"


def fit_moved(table, *kept):
    """Every number that a fit gives to a department or an item-store is another one, but for `kept`. The steps are large, so
    that rounding hides none, and one k comes to lie on its floor and one on its ceiling, so that no count of them stays
    either. The prices take steps of their own, so that two SKUs which shared one no longer do."""
    for n, row in enumerate(table["item_stores"]):
        k_hat = {0: 0.004, 1: 2e6}.get(n, row["k_hat"] * 4)
        others = {"trend": row["trend"] + 0.375, "k_hat": k_hat, "k": min(max(k_hat, 0.01), 1e6), "level": [x + 1.3125 for x in row["level"]], "zero_share": row["zero_share"] + 0.125,
                  "list_price_cents": [x + 110 + 10 * (n % 7) for x in row["list_price_cents"]], "level_se": [x * 1.5 for x in row["level_se"]]}
        row.update({key: x for key, x in others.items() if key not in kept})
    for d in table["departments"]:
        effects = d["effects"]
        effects.update(weekday=[x * 1.5 for x in effects["weekday"]], snap=effects["snap"] + 0.375, season=[[a + 0.125, b - 0.125] for a, b in effects["season"]],
                       events={k: x + 0.375 for k, x in effects["events"].items()})


def in_a_run(folder, t, shape=ZERO_INFLATED) -> K.Run:
    """These tables' set, written in a smoke run, so that there is a result.json."""
    run = K.Run(folder, shape, kind="smoke")
    run.tables = t
    assert run.index
    return run


def shown_by(run) -> dict:
    """{what: its text} of all that is open: every file outside sealed/, the output and result.json. Without their SHA-256
    hashes, since those of a sealed file and of its source do change."""
    texts = {name: p.read_text() for p in run.out.rglob("*") if p.is_file() and not (name := p.relative_to(run.out).as_posix()).startswith("sealed/")}
    texts |= {PRINTED: run.done.text, RESULT: (run.run_dir / "result.json").read_text()}
    return {name: re.sub(r"\b[0-9a-f]{64}\b", "", text) for name, text in texts.items()}


def differ(one: dict, two: dict) -> list[str]:
    return sorted(name for name in one.keys() | two.keys() if one.get(name) != two.get(name))


def counts(run) -> list:
    """What the sealed record counts: in the spread of the train worlds (protocol 3.5), and as items of one kind (11.2)."""
    spread = run.sealed_record["spread"]
    return [run.sealed_record["unique_items"], spread["s_b"]["unshifted"], spread["s_D"]["unshifted"], spread["s_D"]["levels"]]


def test_nothing_of_a_test_store_or_of_a_test_worlds_draw_shows_in_the_open(tmp_path, monkeypatch):
    """L2, L3 and V18. Every number of the test stores' file changes here, and so do the keys of the test worlds and with them
    their draws, as under another secret part. Of the index only the hashes of the sealed files and of their source change.
    It takes FULL, whose train worlds have a spread, so that the counts of 3.5's labels change as well."""
    before = in_a_run(tmp_path / "before", K.tables(K.FULL), K.FULL)
    gen, t = K.gen(), K.tables(K.FULL)
    key = gen.world_key
    monkeypatch.setattr(gen, "world_key", lambda store, first_day, draw, secret: key(store, first_day, draw, secret[::-1] if store in K.FULL.of_role("test") else secret))
    fit_moved(t.test_params)
    t.test_params["report"] = {"note": "another report of that fit"}
    for read in t.test_params["inputs"]:  # V6 closes these counts too
        read.update({k: read[k] + 7 for k in ("items", "rows", "not_whole_cents") if k in read})
    after = in_a_run(tmp_path / "after", t, K.FULL)
    assert all(a != b for a, b in zip(counts(before), counts(after), strict=True))  # or a count that shows would go unseen below
    assert {"open/record.json", K.ARMS, "open/train/SIM_A3-225-1.json", "open/dev/SIM_B1-613-1.json", "index.json", PRINTED, RESULT} <= shown_by(before).keys()
    assert differ(shown_by(before), shown_by(after)) == []
    sealed = {path for path in before.worlds if path.startswith("sealed/")}
    assert {path for path, w in before.worlds.items() if w["world_key"] != after.worlds[path]["world_key"]} == sealed
    assert changed_worlds(before.index, after.index) == {before.worlds[path]["world_id"] for path in sealed}
    assert rest_of(before.index, "test_params", "sealed") == rest_of(after.index, "test_params", "sealed")


def test_what_git_takes_shows_no_estimate_and_no_draw(tmp_path):
    """D-0307. The index, the output and result.json are committed. With other estimates in both files and another secret part
    they say the same, but for hashes. What stays is what they do tell of: the standard errors behind V9's three numbers, the
    mean sales behind the shelf lives and packs, and the envelope behind 8.2's labels."""
    before, t = in_a_run(tmp_path / "before", K.tables(ZERO_INFLATED)), K.tables(ZERO_INFLATED)
    t.secret, fitted = K.SECRET[::-1], t.params["fitted"]
    fit_moved(t.test_params, "level_se")
    fit_moved(fitted, "level_se")
    for sku, beta in zip(fitted["skus"], (-4.5, -3.5, -9.25, -1.375, 0.4375), strict=True):  # each stays with its source
        sku.update(beta_tilde=beta, loading=sku["loading"] + 0.125, **({"b_hat": -beta, "margin": -1 / beta} if sku["source"] in ("data", "weak") else {}))
    for d, (lo, hi) in zip(fitted["departments"], ((76, 124), (93, 98)), strict=True):  # and each range of prices with its levels
        d.update(beta_d=d["beta_d"] - 0.625, s_d=d["s_d"] + 0.125, m_lo=lo, m_hi=hi)
    after = in_a_run(tmp_path / "after", t)
    assert len(changed_worlds(before.index, after.index)) == len(before.worlds)
    in_git = lambda run: {name: text for name, text in shown_by(run).items() if name in ("index.json", ".gitignore", PRINTED, RESULT)}
    assert len(in_git(before)) == 4 and differ(in_git(before), in_git(after)) == []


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
