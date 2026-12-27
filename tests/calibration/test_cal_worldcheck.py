"""analysis/calibration/worldcheck.py, env_spec 5.2's check before G2, on worlds built from the test run's parameter
file (runkit.world). T2.6 writes the real ones."""
import json
import math

import numpy as np
import pytest
from runkit import world

from analysis.calibration import fit, rules, worldcheck
from storegym.world import GRID

LIST = 5


@pytest.fixture(scope="module")
def checked(done, tmp_path_factory):
    """(the check's open report, the worlds, the report with small groups too): two train and two dev worlds, with ln r
    drawn as 5.2 step 4 says."""
    folder, rng, worlds = tmp_path_factory.mktemp("worlds"), np.random.default_rng(1), []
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
    return worldcheck.check(done.out, [folder]), worlds, worldcheck.check(done.out, [folder], few=1)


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
    list. Written out here from the profit per day, (p - c) min((p / p_ref)^beta, 8)."""
    report, worlds, whole = checked
    count, corners, gains = {}, {}, {}
    for w in worlds:
        k = w["skus"]
        for i, source in enumerate(k["source"]):
            lo, hi = k["price_range"][i]
            price = [math.floor(100 * k["list_price"][i] * GRID[j] + 0.5 + 1e-9) / 100 for j in range(8)]
            profit = {j: (price[j] - k["unit_cost"][i]) * min((price[j] / k["list_price"][i]) ** k["elasticity"][i], 8.0) for j in range(lo, hi + 1)}
            best = max(profit, key=profit.get)
            count[source] = count.get(source, 0) + 1
            corners[source] = corners.get(source, 0) + (best in (lo, hi) and best != LIST)
            gains.setdefault(source, []).append(profit[best] / profit[LIST] - 1)
    assert {k: (v["sku_worlds"], v["corners"]) for k, v in report["corners"].items()} == {k: (n, corners[k]) for k, n in count.items()}
    for k, v in gains.items():
        got, small = whole["static_gain_over_list"][k], sum(x["source"] == k for x in done.skus) < 5
        assert (got["median"], got["p90"]) == pytest.approx((np.median(v), np.quantile(v, 0.9)), abs=1e-9)
        assert report["static_gain_over_list"][k] == ({"n": len(v)} if small else got)
    assert all(report["corners"][k]["corners"] == 0 for k in ("edge_inelastic", "edge_elastic", "wrong_sign") if k in count)  # by construction
    assert report["too_many_corners"] == (corners["data"] > 0.1 * count["data"])


def test_the_draws_spread_is_set_beside_the_departments_standard_error(done, checked):
    report, worlds, whole = checked
    train, seen = [w for w in worlds if w["family"] == "train"], 0
    for x, shown in zip(whole["departments"], report["departments"], strict=True):
        mine = [i for i, g in enumerate(done.dept) if g == x["dept"] and done.skus[i]["source"] in ("data", "weak")]
        assert x["drawn_skus"] == len(mine)
        assert x["s_d"] == next(g["s_d"] for g in done.fitted["departments"] if g["dept"] == x["dept"])
        means = [np.mean([math.log(w["skus"]["draw_r"][i]) for i in mine]) for w in train]
        assert x["sd_of_mean_log_r"] == (pytest.approx(np.std(means, ddof=1)) if mine else None)
        assert shown == (x if len(mine) >= 5 else {**x, "sd_of_mean_log_r": None})
        seen += len(mine) > 1
    assert seen  # with one SKU its spread and that of the mean are the same number


def test_the_fits_side_of_the_report(done, checked):
    report, _, whole = checked
    assert report["classification_band"] == done.result["classification_band"] and report["classification_band"]["ledger_seq"] > 0
    assert report["criterion"] == done.result["criterion"] and all(d["ledger_seq"] > 0 for d in report["criterion"]["decisions"])
    assert report["selected"] == done.result["selected"] and report["source_counts"] == done.result["source_counts"]
    for name, x in report["beta_tilde"].items():
        values = [k["beta_tilde"] for k in done.skus if k["shelf_class"] == name]
        assert x["n"] == len(values) and x["wrong_sign"] == sum(v >= 0 for v in values)
        assert not values or whole["beta_tilde"][name]["median"] == pytest.approx(np.median(values))
        assert x.get("median") == (whole["beta_tilde"][name]["median"] if len(values) >= 5 else None)
    assert report["level_correlation"] == done.result["level_correlation"]  # E3
    assert report["s"]["median"] == pytest.approx(np.median([x["s"] for x in done.skus]))
    assert report["loading"]["p90"] == pytest.approx(np.quantile([x["loading"] for x in done.skus], 0.9)) and report["loadings_floored_at_0"] == done.result["loadings_floored_at_0"]
    masses = [m["truncated_mass"] for m, x in zip(done.sku_report, done.skus, strict=True) if x["source"] in ("data", "weak")]
    mass = report["truncated_mass"]  # the fixed sentence prints the mean, with the smallest and the largest in brackets (V9 of T2.6c-words.md)
    assert [mass[k] for k in ("mean", "smallest", "largest")] == pytest.approx([np.mean(masses), min(masses), max(masses)])
    assert all({"min", "max", "smallest", "largest"}.isdisjoint(x) for x in (report["s"], report["loading"], *report["beta_tilde"].values(), *report["static_gain_over_list"].values()))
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
    refused(done, tmp_path / "0", all_four[:3], "3 worlds, ")
    refused(done, tmp_path / "1", [*all_four[:3], {**all_four[3], "family": "test"}], "seal")
    refused(done, tmp_path / "2", [*all_four[:3], {**all_four[3], "shift": {"factor": "s_D", "value": 0.5}}], "not a nominal train or dev world")
    other = {**all_four[3], "skus": {**all_four[3]["skus"], "elasticity": [2 * b for b in all_four[3]["skus"]["elasticity"]]}}
    refused(done, tmp_path / "3", [*all_four[:3], other], "are not those of the parameter file")


def test_groups_of_fewer_than_five_skus_give_their_count_only(done, checked, tmp_path):
    """Event 2914, on D-0307. With a limit above the set's number of SKUs every group is too small; with 1 none is."""
    whole = checked[2]
    n = sum(x["source"] in ("data", "weak") for x in done.skus)
    for k, w in enumerate(checked[1]):
        (tmp_path / f"{k}.json").write_text(json.dumps(w))
    report = worldcheck.check(done.out, [tmp_path], few=1000)
    assert report["truncated_mass"] == {"n": n} and all(set(x) == {"n"} for x in (report["s"], report["loading"], *report["static_gain_over_list"].values()))
    assert all(set(x) == {"n", "wrong_sign"} for x in report["beta_tilde"].values())
    assert all(x["sd_of_mean_log_r"] is None for x in report["departments"]) and any(x["sd_of_mean_log_r"] for x in whole["departments"])
    assert n >= 5 and whole["truncated_mass"] == checked[0]["truncated_mass"] and all("median" in x for x in whole["static_gain_over_list"].values())


def test_the_report_holds_no_list_of_estimates(checked):
    """It is committed, and Hari's answer to Q-020 allows no file of fitted parameters: a distribution is given by its
    quantiles."""
    def lists(x):
        return [x] * isinstance(x, list) + [y for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()) for y in lists(v)]
    assert max(sum(isinstance(v, float) for v in x) for x in lists(json.loads(json.dumps(checked[0], default=fit.plain)))) <= 2


def test_the_program_writes_its_report(done, tmp_path, monkeypatch):
    for store in done.split["train_dev"]:
        for w in (0, 1):
            (tmp_path / f"{store}-{w}.json").write_text(json.dumps(world(done, store, w)))
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path / "run"))
    (tmp_path / "run").mkdir()
    worldcheck.main([str(done.out), *(str(f) for f in sorted(tmp_path.glob("*.json")))])
    r, whole = (json.loads((tmp_path / "run" / name).read_text()) for name in ("result.json", "blobs/result_with_small_groups.json"))
    assert r["metrics"]["data_corner_share"] == r["corners"]["data"]["share"] and r["data_origin"] == "simulated"
    assert whole["s"] == r["s"] and all("median" in x for x in whole["static_gain_over_list"].values())
