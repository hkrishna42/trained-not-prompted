"""analysis/calibration/worldcheck.py, env_spec 5.2's check before G2, on worlds built from the test run's parameter
file (runkit.world). T2.6 writes the real ones."""
import json
import math
from collections import Counter

import numpy as np
import pytest
from runkit import edited_by, groups, numbers, world

from analysis.calibration import fit, rules, worldcheck
from storegym.world import GRID

LIST = 5


def check_worlds(done, folder):
    """(the program's open report, the worlds, its closed one with the small groups): two train and two dev worlds, with
    ln r drawn as 5.2 step 4 says."""
    rng, worlds = np.random.default_rng(1), []
    s, loading = (np.array([x[k] for x in done.skus]) for k in ("s", "loading"))
    drawn = np.array([x["source"] in ("data", "weak") for x in done.skus])
    for w in (0, 1):
        for store in done.split["train_dev"]:
            z = {g: rng.normal() for g in sorted(set(done.dept))}
            r = np.where(drawn, np.exp(rules.log_ratio(s, loading, np.array([z[g] for g in done.dept]), rng.normal(size=len(s)), math.log(3) / 3)), 1.0)
            worlds.append(world(done, store, w, r))
            ranges = worlds[-1]["skus"]["price_range"]  # every other SKU may not go above list, which then is no corner
            worlds[-1]["skus"]["price_range"] = [[lo, LIST if i % 2 else hi] for i, (lo, hi) in enumerate(ranges)]
            (folder / f"{store}-{w}.json").write_text(json.dumps(worlds[-1]))
    out = folder / "run"
    out.mkdir()
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("HARNESS_RUN_DIR", str(out))
        worldcheck.main([str(done.out), str(folder)])
    return json.loads((out / "result.json").read_text()), worlds, json.loads((out / "blobs" / fit.WHOLE).read_text())


@pytest.fixture(scope="module")
def checked(done, tmp_path_factory):
    return check_worlds(done, tmp_path_factory.mktemp("worlds"))


@pytest.fixture(scope="module")
def checked_few(few, tmp_path_factory):
    return check_worlds(few, tmp_path_factory.mktemp("few_worlds"))


@pytest.mark.parametrize("r,best,gain", [(3 ** (-1 / 3), 7, 0.086), (1 / 1.2, 6, 0.019), (1.0, LIST, 0.0), (1.2, LIST, 0.0), (3 ** (1 / 3), 4, 0.102)])
def test_static_prices_are_those_of_the_specs_table(done, r, best, gain):
    """env_spec 5.2's table for b_hat = 4.00 (g = 0.25): the best grid price and its static gain over list."""
    w = world(done, done.split["train_dev"][0], 0)
    n = len(done.items)
    w["skus"] |= {"list_price": [100.0] * n, "unit_cost": [75.0] * n, "elasticity": [-4.0 * r] * n, "draw_r": [r] * n, "source": ["data"] * n, "price_range": [[0, 7]] * n}
    j, g = worldcheck.static_optimum(worldcheck.load_world(w))
    assert set(j) == {best} and g == pytest.approx(np.full(n, gain), abs=5e-4)


def test_corners_and_gains_are_counted_by_source(done, checked):
    """A corner: the best allowed grid price, with stock not limiting, is the lowest or the highest allowed and is not
    list. Written out here from the profit per day, (p - c) min((p / p_ref)^beta, 8). The record says how many SKUs have a
    corner, a SKU-world that is none, or a gain (D-0409)."""
    report, worlds, whole = checked
    corner, gain = {}, {}  # by source and SKU, over the worlds
    for w in worlds:
        k = w["skus"]
        for i, source in enumerate(k["source"]):
            lo, hi = k["price_range"][i]
            price = [math.floor(100 * k["list_price"][i] * GRID[j] + 0.5 + 1e-9) / 100 for j in range(8)]
            profit = {j: (price[j] - k["unit_cost"][i]) * min((price[j] / k["list_price"][i]) ** k["elasticity"][i], 8.0) for j in range(lo, hi + 1)}
            best = max(profit, key=profit.get)
            corner.setdefault(source, {}).setdefault(i, []).append(best in (lo, hi) and best != LIST)
            gain.setdefault(source, {}).setdefault(i, []).append(profit[best] / profit[LIST] - 1)
    assert set(whole["corners"]) == set(whole["static_gain_over_list"]) == set(corner) == {x["source"] for x in done.skus}
    skus_with, worlds_of = lambda by_sku, such: sum(any(map(such, v)) for v in by_sku.values()), lambda by_sku: [x for v in by_sku.values() for x in v]
    for source, by_sku in corner.items():
        every, gains, got = worlds_of(by_sku), worlds_of(gain[source]), whole["static_gain_over_list"][source]
        kinds = {"corner": {"items": skus_with(by_sku, bool)}, "other": {"items": skus_with(by_sku, lambda x: not x)}}
        assert whole["corners"][source] == {"items": len(by_sku), "sku_worlds": len(every), "corners": sum(every), "share": pytest.approx(np.mean(every)), "by_kind": kinds}
        assert (got["items"], got["median"], got["p90"]) == (len(by_sku), pytest.approx(np.median(gains), abs=1e-9), pytest.approx(np.quantile(gains, 0.9), abs=1e-9))
        assert got["by_kind"] == {"gain": {"items": skus_with(gain[source], lambda x: x > 0)}}
        assert source == "data" or not any(every)  # by construction
    assert report["too_many_corners"] == whole["too_many_corners"] == (np.mean(worlds_of(corner["data"])) > 0.1)


@pytest.mark.parametrize("n", [1, 4, 5])
def test_corners_and_gains_of_a_few_skus_stay_closed(done, checked, tmp_path, n):
    """D-0409, asked of the worlds: n of the six `data` SKUs have a range that ends at their best price, and the others may
    ask list only. With one to four the number of corners, which gives that of the other SKU-worlds too, and the distribution
    of the gains are closed. Whether the corners are too many is still said."""
    best = [worldcheck.static_optimum(worldcheck.load_world(w))[0] for w in checked[1]]
    data = [i for i, x in enumerate(done.skus) if x["source"] == "data"]
    chosen = [i for i in data if any(j[i] != LIST for j in best)][:n]
    for k, w in enumerate(json.loads(json.dumps(checked[1]))):
        for i in data:
            w["skus"]["price_range"][i] = sorted((int(best[k][i]), LIST)) if i in chosen else [LIST, LIST]
        (tmp_path / f"{k}.json").write_text(json.dumps(w))
    whole = worldcheck.check(done.out, [tmp_path])
    report, corners, gain = fit.published(json.loads(json.dumps(whole, default=fit.plain))), whole["corners"]["data"], whole["static_gain_over_list"]["data"]
    count = sum(int(j[i]) != LIST for i in chosen for j in best)
    assert (corners["corners"], corners["share"], corners["by_kind"]["corner"], gain["by_kind"]) == (count, count / 24, {"items": n}, {"gain": {"items": n}}) and corners["by_kind"]["other"]["items"] >= 5
    closed = lambda table: {"items": 6, "by_kind": {k: {**v, "says": fit.TOO_FEW} for k, v in table["by_kind"].items()}}
    assert report["corners"]["data"] == (closed(corners) if n < 5 else corners) and report["static_gain_over_list"]["data"] == (closed(gain) if n < 5 else gain)
    assert report["too_many_corners"] == (count / 24 > 0.1)


def test_only_more_than_a_tenth_of_corners_is_too_many(done, checked, tmp_path, monkeypatch):
    """Here the range of every data-sourced SKU ends at its best price, so each is a corner unless that is list. The
    limit is put at the share of corners that this gives, and then just below it."""
    data, best = [i for i, x in enumerate(done.skus) if x["source"] == "data"], []
    for k, w in enumerate(json.loads(json.dumps(checked[1]))):
        j = worldcheck.static_optimum(worldcheck.load_world(w))[0]
        for i in data:
            w["skus"]["price_range"][i] = sorted((int(j[i]), LIST))
        best += [int(j[i]) for i in data]
        (tmp_path / f"{k}.json").write_text(json.dumps(w))
    share = np.mean([j != LIST for j in best])
    assert share > 0
    for limit, too_many in ((share, False), (0.99 * share, True)):
        monkeypatch.setattr(worldcheck, "CORNER_LIMIT", limit)
        report = worldcheck.check(done.out, [tmp_path])
        assert report["corners"]["data"]["share"] == pytest.approx(share) and report["too_many_corners"] == too_many


def test_the_draws_spread_is_set_beside_the_departments_standard_error(done, checked):
    _, worlds, whole = checked
    train, seen = [w for w in worlds if w["family"] == "train"], 0
    for x, g in zip(whole["departments"], done.fitted["departments"], strict=True):
        mine = [i for i, dept in enumerate(done.dept) if dept == g["dept"] and done.skus[i]["source"] in ("data", "weak")]
        means = [np.mean([math.log(w["skus"]["draw_r"][i]) for i in mine]) for w in train]
        assert x == {"dept": g["dept"], "items": int((done.dept == g["dept"]).sum()), "s_d": g["s_d"],
                     "drawn": {"items": len(mine), "sd_of_mean_log_r": pytest.approx(np.std(means, ddof=1)) if mine else None}}
        seen += len(mine) > 1
    assert seen  # with one SKU its spread and that of the mean are the same number


def test_the_fits_side_of_the_report(done, checked):
    _, _, report = checked
    assert report["classification_band"] == done.result["classification_band"] and report["classification_band"]["ledger_seq"] > 0
    assert report["criterion"] == done.result["criterion"] and all(d["ledger_seq"] > 0 for d in report["criterion"]["decisions"])
    assert report["selected"] == done.result["selected"] and report["source_counts"] == done.whole["source_counts"]
    for name, x in report["beta_tilde"]["by_class"].items():
        values = [k["beta_tilde"] for k in done.skus if k["shelf_class"] == name]
        assert x["items"] == len(values) and x["wrong_sign"] == sum(v >= 0 for v in values) and x["median"] == pytest.approx(np.median(values))
    assert report["level_correlation"] == done.whole["level_correlation"]  # E3
    assert report["s"]["median"] == pytest.approx(np.median([x["s"] for x in done.skus]))
    assert report["loading"]["p90"] == pytest.approx(np.quantile([x["loading"] for x in done.skus], 0.9)) and report["loadings_floored_at_0"] == done.result["loadings_floored_at_0"]
    masses = [m["truncated_mass"] for m, x in zip(done.sku_report, done.skus, strict=True) if x["source"] in ("data", "weak")]
    mass = report["truncated_mass"]  # the fixed sentence prints the mean, with the smallest and the largest in brackets (V9 of T2.6c-words.md)
    assert mass == {"items": 6, "mean": pytest.approx(np.mean(masses)), "smallest": min(masses), "largest": max(masses)}  # with five quantiles too, these would give all six
    assert all({"min", "max", "smallest", "largest"}.isdisjoint(x) for x in (report["s"], report["loading"], *report["beta_tilde"]["by_class"].values(), *report["static_gain_over_list"].values()))
    assert report["worlds"]["train"] == report["worlds"]["dev"] == 2 and len(report["worlds"]["sha256"]) == 4


def refused(done, tmp_path, worlds, match):
    for i, w in enumerate(worlds):
        (tmp_path / f"{i}.json").write_text(json.dumps(w))
    with pytest.raises((ValueError, PermissionError), match=match):
        worldcheck.check(done.out, [tmp_path])


def test_only_nominal_train_and_dev_worlds_of_this_parameter_file_are_read(done, tmp_path):
    """5.2: test worlds are not used, and storegym's seal refuses them. A world missing, shifted, or written from
    another parameter file stops the check."""
    all_four = [world(done, store, w) for w in (0, 1) for store in done.split["train_dev"]]
    for k in range(4):
        (tmp_path / str(k)).mkdir()
    refused(done, tmp_path / "0", all_four[:3], r"3 worlds, \{'train': 2, 'dev': 1\}; the parameter file has \{'train': 2, 'dev': 2\}")
    refused(done, tmp_path / "1", [*all_four[:3], {**all_four[3], "family": "test"}], "seal")
    refused(done, tmp_path / "2", [*all_four[:3], {**all_four[3], "shift": {"factor": "s_D", "value": 0.5}}], "not a nominal train or dev world")
    other = {**all_four[3], "skus": {**all_four[3]["skus"], "elasticity": [2 * b for b in all_four[3]["skus"]["elasticity"]]}}
    refused(done, tmp_path / "3", [*all_four[:3], other], "are not those of the parameter file")
    windows = done.fitted["windows"]  # one world for every window and store
    with pytest.raises(ValueError, match=r"the parameter file has \{'train': 4, 'dev': 2\}"):
        worldcheck.read_worlds(sorted((tmp_path / "0").iterdir()), done.fitted | {"windows": [windows[0], *windows]})


def test_a_world_given_twice_is_refused(done, tmp_path):
    """The count of each split is right here: one dev world is there twice, and the other is missing."""
    worlds = [world(done, store, w) for w in (0, 1) for store in done.split["train_dev"]]
    refused(done, tmp_path, [*worlds[:3], worlds[2]], r"3\.json: the same world as .*2\.json")


def test_wrong_signs_floored_loadings_and_worlds_are_counted(done, checked, tmp_path):
    """On a copy of the fit's files in which one estimate has the wrong sign, another SKU's loading is floored at 0, and there
    is a second train window. The loadings' distribution is that of the others."""
    (tmp_path / "fit" / "blobs").mkdir(parents=True)
    (tmp_path / "worlds").mkdir()
    table = json.loads((done.out / "blobs" / "parameters.json").read_text())
    i = next(i for i, x in enumerate(table["fitted"]["skus"]) if x["beta_tilde"] < 0)
    table["fitted"]["skus"][i]["beta_tilde"], shelf = 0.3, table["fitted"]["skus"][i]["shelf_class"]
    table["fitted"]["skus"][i - 1]["loading"] = 0.0
    table["fitted"]["windows"].insert(0, table["fitted"]["windows"][0])
    (tmp_path / "fit" / "blobs" / "parameters.json").write_text(json.dumps(table))
    (tmp_path / "fit" / "blobs" / fit.WHOLE).write_text((done.out / "blobs" / fit.WHOLE).read_text())
    for k, w in enumerate(checked[1] + [{**w, "world_id": f"{w['world_id']}, again"} for w in checked[1] if w["family"] == "train"]):
        (tmp_path / "worlds" / f"{k}.json").write_text(json.dumps(w))
    report = worldcheck.check(tmp_path / "fit", [tmp_path / "worlds"])
    now, before = (r["beta_tilde"]["by_class"] for r in (report, checked[2]))
    assert {c: now[c]["wrong_sign"] - before[c]["wrong_sign"] for c in now} == {c: c == shelf for c in now}
    left = [x["loading"] for x in done.skus if x is not done.skus[i - 1]]
    assert min(left) > 0 and (report["loading"]["items"], report["loading"]["p10"]) == (len(left), pytest.approx(np.quantile(left, 0.1)))
    assert (report["worlds"]["train"], report["worlds"]["dev"], report["metrics"]["worlds"]) == (4, 2, 6)


def test_groups_of_fewer_than_five_skus_give_their_count_only(few, checked_few):
    """D-0329, on departments of five, four and one item, with the numbers by item from the fit's closed files and from the
    worlds. What is shown of the larger groups is what the closed report has. How many SKUs are drawn, and how many have the
    wrong sign, stands over all items too: so no department gives the first and no class the second."""
    report, worlds, whole = checked_few
    says, small = {"says": fit.TOO_FEW}, [g for g in groups(whole) if 0 < g["items"] < 5]
    of_items = [few.sku_report, *(g for w in worlds for g in (w["skus"]["draw_r"], worldcheck.static_optimum(worldcheck.load_world(w))[1].tolist()))]
    rest = {k: v for k, v in report.items() if k not in ("static_gain_over_list", "beta_tilde", "s", "loading", "truncated_mass")}  # quantiles and ends, each over five SKUs or more
    for closed in (numbers(small), numbers(of_items)):
        assert len(closed) > 10 and not closed & numbers(rest)
    assert all(set(g) - {"dept"} == {"items", "says"} for g in groups(report) if 0 < g["items"] < 5)
    first = whole["departments"][0]
    assert first["items"] == 5 > first["drawn"]["items"] > 0  # the department is large enough, and its drawn SKUs are not
    assert report["departments"] == [{**first, "drawn": says}, {"dept": "FOODS_2", "items": 4, **says}, {"dept": "FOODS_3", "items": 1, **says}]
    of_source, of_class = (Counter(x[k] for x in few.skus) for k in ("source", "shelf_class"))
    assert max(of_source.values()) >= 5 > min(of_source.values()) and max(of_class.values()) < 5
    assert report["corners"] == {k: whole["corners"][k] if n >= 5 else {"items": n, **says} for k, n in of_source.items()}
    gain = {"gain": {"items": 3, **says}}  # three of the five gain, and too few to show it (D-0409)
    assert report["static_gain_over_list"] == {k: {"items": n, "by_kind": gain} if n >= 5 else {"items": n, **says} for k, n in of_source.items()}
    assert {k: v["by_kind"]["gain"]["items"] for k, v in whole["static_gain_over_list"].items()} == {k: 3 * (n >= 5) for k, n in of_source.items()}
    assert report["beta_tilde"] == {"by_class": {k: {"items": n, **says} for k, n in of_class.items()}} and all("wrong_sign" in x for x in whole["beta_tilde"]["by_class"].values())
    assert report["source_counts"] == few.result["source_counts"] and whole["source_counts"] == few.whole["source_counts"]
    assert report["s"] == whole["s"] and report["truncated_mass"] == whole["truncated_mass"] and report["too_many_corners"] == whole["too_many_corners"]


def test_the_report_holds_no_list_of_estimates(checked):
    """It is committed, and Hari's answer to Q-020 allows no file of fitted parameters: a distribution is given by its
    quantiles."""
    def lists(x):
        return [x] * isinstance(x, list) + [y for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()) for y in lists(v)]
    assert max(sum(isinstance(v, float) for v in x) for x in lists(json.loads(json.dumps(checked[0], default=fit.plain)))) <= 2


def test_the_code_is_hashed_before_the_worlds_are_checked(done, checked, tmp_path, monkeypatch):
    for k, w in enumerate(checked[1]):
        (tmp_path / f"{k}.json").write_text(json.dumps(w))
    hashes, read = {fit.shown(f): fit.sha256(f) for f in tmp_path.iterdir()}, worldcheck.read_worlds

    def then_edit(*a):
        worlds = read(*a)
        for f in tmp_path.iterdir():
            f.write_text("another world")
        return worlds
    monkeypatch.setattr(worldcheck, "read_worlds", then_edit)
    edited_by(monkeypatch, worldcheck, "read_worlds")
    r = worldcheck.check(done.out, [tmp_path])
    assert r["code"] == "as it ran" and r["worlds"]["sha256"] == hashes  # and so are the worlds


def test_the_program_reads_files_as_well_as_folders_and_needs_a_run(done, checked, tmp_path, monkeypatch):
    files = []
    for k, w in enumerate(checked[1]):
        files.append(str(tmp_path / f"{k}.json"))
        (tmp_path / f"{k}.json").write_text(json.dumps(w))
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path / "run"))
    (tmp_path / "run").mkdir()
    worldcheck.main([str(done.out), *files])
    r = json.loads((tmp_path / "run" / "result.json").read_text())
    assert {**r, "worlds": 0} == {**checked[0], "worlds": 0} and r["data_origin"] == "simulated" and r["metrics"] == {"worlds": 4}
    monkeypatch.delenv("HARNESS_RUN_DIR")
    with pytest.raises(SystemExit):
        worldcheck.main([str(done.out), *files])
