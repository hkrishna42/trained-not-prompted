"""analysis/fitted_dispersions.py on constructed parameter files. The expected values are worked out by hand in
docs/review_responses/T2.4-expected.md, section 1."""
import json

import numpy as np
import pytest
import sizes_t24

from analysis import fitted_dispersions
from analysis.calibration import fit

PLAIN = "plain_size_with_the_same_variance"
QUANTILES = ("p10", "p25", "median", "p75", "p90")


def constructed(zero_inflated=True, origin="simulated"):
    """Input A: department A has k = 1 to 10 and no extra zeros, department B k = 2 and a zero share of 0.5; five items at
    two stores each."""
    items = [("A", "short", f"a{i}") for i in range(5)] + [("B", "non_perishable", f"b{i}") for i in range(5)]
    rows = [{"item": item, "store": store, "k_hat": k, "k": k, "zero_share": 0.0 if dept == "A" else 0.5}
            for i, (dept, _, item) in enumerate(items) for j, store in enumerate(("S1", "S2")) for k in [2.0 * i + j + 1 if dept == "A" else 2.0]]
    return {"data_origin": origin, "fitted": {"specification": {"zero_inflated": zero_inflated}, "item_stores": rows,
                                              "skus": [{"item": item, "dept": dept, "shelf_class": shelf} for dept, shelf, item in items]}}


@pytest.fixture
def run(tmp_path, monkeypatch):
    """The open and the closed record that the program writes for a parameter file."""
    def go(table):
        blobs, out = tmp_path / "fit" / "blobs", tmp_path / "out"
        blobs.mkdir(parents=True)
        out.mkdir()
        (blobs / "parameters.json").write_text(json.dumps(table))
        (blobs / "test_store_parameters.json").write_text("no JSON: this file stays closed")
        monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
        fitted_dispersions.main([str(tmp_path / "fit")])
        return tuple(json.loads((out / name).read_text()) for name in ("result.json", f"blobs/{fit.WHOLE}"))
    return go


def shown(items, *values):
    return {"items": items, **{q: pytest.approx(v) for q, v in zip(QUANTILES, values, strict=True)}}


def test_quantiles_over_all_by_department_and_by_class(run):
    report, whole = run(constructed())
    a, two, half = shown(5, 1.9, 3.25, 5.5, 7.75, 9.1), shown(5, *[2] * 5), shown(5, *[0.5] * 5)
    groups = lambda b: {"by_dept": {"A": a, "B": b}, "by_class": {"short": a, "medium": {"items": 0}, "non_perishable": b}}
    assert report["k"] == {**shown(10, 2, 2, 2, 5.25, 8.1), **groups(two)}
    assert report[PLAIN] == {**shown(10, 0.5, 0.5, 0.75, 5.25, 8.1), **groups(half)}
    assert report == whole and report["metrics"] == {"item_stores": 20}


def test_the_plain_size_has_the_variance_of_the_zero_inflated_form():
    """Two pairs by hand, and the variances worked out at a mean of 3 before the extra zeros."""
    assert [fitted_dispersions.plain_size(k, pi) for k, pi in ((1.0, 0.2), (0.5, 0.0))] == pytest.approx([2 / 3, 0.5])
    k, pi, lam = 1.5, 0.3, 3.0
    mean, square = (1 - pi) * lam, (1 - pi) * (lam + lam**2 / k + lam**2)
    assert mean + mean**2 / fitted_dispersions.plain_size(k, pi) == pytest.approx(square - mean**2)


def test_a_small_department_closes_every_department_and_nothing_else(run):
    table = constructed()
    table["fitted"]["skus"][-1]["dept"] = "C"
    report, whole = run(table)
    for size in ("k", PLAIN):
        assert report[size]["by_dept"] == {d: {"items": n, "says": fit.TOO_FEW} for d, n in (("A", 5), ("B", 4), ("C", 1))}
        assert whole[size]["by_dept"]["A"]["median"] == 5.5
        assert {k: v for k, v in report[size].items() if k != "by_dept"} == {k: v for k, v in whole[size].items() if k != "by_dept"}


def test_the_negative_binomial_has_no_second_size(run):
    assert PLAIN not in run(constructed(zero_inflated=False))[1]


def test_the_size_is_the_one_that_a_world_carries(run):
    table = constructed()
    for x in table["fitted"]["item_stores"]:
        x["k_hat"], x["k"] = 0.004, 0.01
    assert run(table)[0]["k"]["median"] == 0.01


def test_the_record_says_what_it_was_made_from(run, tmp_path):
    report, _ = run(constructed())
    assert report["parameters_sha256"] == fit.sha256(tmp_path / "fit" / "blobs" / "parameters.json") and report["fit"] == str((tmp_path / "fit").resolve())
    assert (report["data_origin"], report["specification"], report["code"]["tree"]) == ("simulated", {"zero_inflated": True}, fit.code_version()["tree"])


def test_an_old_copy_of_storegym_stops_it_on_recorded_sales_only(run, tmp_path, monkeypatch):
    monkeypatch.setattr(fit, "stale_files", lambda: ["world.py"])
    with pytest.raises(RuntimeError, match=r"world\.py"):
        run(constructed(origin="fitted-M5"))
    assert not (tmp_path / "out" / "result.json").exists()


def test_a_runs_own_parameter_file(few, tmp_path, monkeypatch):
    """The format that fit.py writes, with departments of five, four and one items."""
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    fitted_dispersions.main([str(few.out)])
    report = json.loads((tmp_path / "result.json").read_text())
    k = np.array([x["k"] for x in few.fitted["item_stores"]])
    assert report["k"]["items"] == 10 and [report["k"][q] for q in QUANTILES] == pytest.approx(np.quantile(k, (0.1, 0.25, 0.5, 0.75, 0.9)))
    assert {g["items"] for g in report["k"]["by_dept"].values()} == {5, 4, 1} and all("says" in g for g in report["k"]["by_dept"].values())


# ---------------------------------------------------------------- sizes_t24.py, the study of simulated sets behind one sentence of the report
def test_errors_of_the_sizes_by_what_an_item_store_sells():
    """Two that sell 0.1 and 0.4 a day miss by a factor e upwards and downwards, two that sell 3 a day by nothing."""
    k = np.array([[1.0, 1.0, 2.0, 2.0], [np.e, 1 / np.e, 2.0, 2.0]])
    out = sizes_t24.errors(k, k[:, [0, 0, 2, 2]], np.array([0.1, 0.4, 3.0, 3.0]))
    assert out["0 to 0.5"] == {"item_stores": 2, "k": {"mean_error": pytest.approx(0), "rms_error": pytest.approx(1)}, "plain": {"mean_error": pytest.approx(1), "rms_error": pytest.approx(1)}}
    assert out["2 to 4"] == {"item_stores": 2, "k": {"mean_error": 0, "rms_error": 0}, "plain": {"mean_error": 0, "rms_error": 0}} and out["4 or more"] == {"item_stores": 0}


def test_the_true_values_drawn_again_are_those_of_the_set(done):
    """The set full-size is not kept. Here a set of the same generator is, with its note."""
    from analysis.calibration import m5, simulate
    note = json.loads((done.folder / m5.NOTE).read_text())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(simulate, "load_set", lambda _: note["set"])
        again = json.loads(json.dumps(sizes_t24.drawn_again("small")))
    assert again["item_stores"] == note["truth"]["item_stores"] and [x["elasticity"] for x in again["items"]] == [x["elasticity"] for x in note["truth"]["items"]]


def test_the_sizes_with_suspect_days_kept_are_that_fits(done):
    """Read from the primary fit's estimates in the same way, they are the parameter file's own sizes and zero shares."""
    est = json.loads((done.out / "blobs" / "estimates.json").read_text())
    own = sizes_t24.kept({"keeps_suspect_days": est["primary"]})
    of = lambda rows: {(x["item"], x["store"]): (pytest.approx(x["k"]), pytest.approx(x["zero_share"])) for x in rows}
    assert of(own) == {(x["item"], x["store"]): (min(max(x["k_hat"], fit.K_MIN), fit.K_MAX), x["zero_share"]) for x in done.fitted["item_stores"]}
    assert {(x["item"], x["store"]) for x in sizes_t24.kept(est)} == set(of(own))
