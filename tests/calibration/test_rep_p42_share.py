"""analysis/p42_share.py. Input C and every expected value are worked out by hand in docs/review_responses/T2.5a-expected.md, section 3.
How the figures are printed is its section 6 (D-0490)."""
import json
from collections import Counter

import numpy as np
import pytest

from analysis import p42_share as program
from analysis.calibration import fit
from storegym import assign

ROWS = json.loads(fit.OPERATING.read_text())["parameters"]
MU = [0.5, 0.1, 0.2, 2, 1, 1.5, 0.05, 0.3, 0.15, 3, 1, 2, 3, 4, 6, 12]
CLASSES = ["short"] * 5 + ["medium"] * 5 + ["non_perishable"] * 6
MARGIN = {0: 0.375, 1: 0.35, 8: 0.35}


def input_c(mu=(), margin=(), classes=(), added=()):
    """Input C, with other values at some places, and SKUs after the last one."""
    skus = [{"item": f"i{k}", "mu_bar": m, "margin": MARGIN.get(k, 0.25), "shelf_class": c, "volume_group": k % 5 + 1} for k, (m, c) in enumerate(zip(MU, CLASSES, strict=True))]
    for name, changes in (("mu_bar", mu), ("margin", margin), ("shelf_class", classes)):
        for k, value in dict(changes).items():
            skus[k][name] = value
    return {"data_origin": "simulated", "parameters": ROWS, "fitted": {"skus": skus + list(added)}}


def shares(record):
    return {(c["shelf_life_by"], c["smallest_perishable_case"]): (c["cannot_be_stocked_at_a_profit_at_list"], c["share"]) for c in record["cells"]}


def test_the_four_cells():
    record = program.check(input_c())
    assert shares(record) == {("sales rate", 4): (4, 0.4), ("SKU position", 4): (5, 0.5), ("sales rate", 1): (0, 0.0), ("SKU position", 1): (1, 0.1)}
    assert [c["nominal"] for c in record["cells"]] == [c["shelf_life_by"] == "sales rate" and c["smallest_perishable_case"] == 4 for c in record["cells"]]
    assert record["perishable_skus"] == 10 and record["P42_is_revisited"] is True


def test_the_rule_reads_the_nominal_cell_and_needs_more_than_a_fifth():
    record = program.check(input_c(mu={6: 0.25}, margin={0: 0.4}))
    assert shares(record)["sales rate", 4] == (2, 0.2) and shares(record)["SKU position", 4] == (4, 0.4) and record["P42_is_revisited"] is False


def test_the_rule_reads_exact_covers():
    """SKU 6 sells 0.13 a day: 21 days of life against a cover of 30.77 days are 0.6825, which is not above 0.69. Against the printed 30 days they would be 0.7."""
    record = program.check(input_c(mu={6: 0.13}, margin={6: 0.31}))
    assert shares(record)["sales rate", 4] == (4, 0.4) and program.nearest(4 / 0.13) == 30


def test_a_number_of_skus_is_printed_as_it_is():
    more = [{"item": f"i{k}", "mu_bar": 2, "margin": 0.25, "shelf_class": "non_perishable", "volume_group": 1} for k in range(16, 23)]
    assert program.check(input_c(added=more))["by_class"]["non_perishable"]["days_of_cover"]["items"] == 13


def test_packs_and_cover_by_class():
    table = program.check(input_c())["by_class"]
    assert table["short"] == {"items": 5, "case_pack": {"items": 5, "median": 4}, "days_of_cover": {"items": 5, "median": 8}}
    assert table["medium"]["case_pack"] == {"items": 5, "median": 4} and table["medium"]["days_of_cover"]["median"] == 15
    assert table["non_perishable"] == {"items": 6, "case_pack": {"items": 6, "p25": 12, "median": 12, "p75": 12}, "days_of_cover": {"items": 6, "p25": 2, "median": 3, "p75": 5}}


def test_the_faster_half_against_the_slower():
    halves = program.check(input_c())["top_half_to_bottom_half"]
    assert halves == {"items": 5, "case_pack": 1.1, "shelf_life": 0.51}
    odd = program.check(input_c(added=[{"item": "i16", "mu_bar": 0.4, "margin": 0.25, "shelf_class": "medium", "volume_group": 1}]))["top_half_to_bottom_half"]
    assert odd == {"items": 5, "case_pack": 1.1, "shelf_life": 0.49}
    assert program.check(input_c(mu={0: 0.3}))["top_half_to_bottom_half"]["shelf_life"] == 0.79  # a tie of SKUs 0 and 7


@pytest.mark.parametrize("cover,printed", [(0.3, 1), (1.4, 1), (3.6, 4), (9.4, 9), (12.4, 10), (12.6, 15), (17.6, 20), (27.4, 25), (34.0, 30), (36.0, 40), (49.0, 40), (51.0, 60), (79.0, 60), (81.0, 100), (900.0, 100)])
def test_a_cover_is_printed_as_the_nearest_of_a_few_numbers(cover, printed):
    assert program.nearest(cover) == printed


# ---------------------------------------------------------------- the open record alone, and our public rules
OPEN = json.loads((fit.ROOT / "results" / "R-20261228-124619-500c8e" / "result.json").read_text())  # the open record of a full-size simulated fit
DAYS = OPEN["dispersion_limits"]["train_and_dev"]["item_stores"] // OPEN["source_counts"]["primary"]["items"] * sum(w["last_day"] - w["first_day"] + 1 for w in OPEN["windows"] if w["split"] == "train")


def totals_behind(shelf_class, form):
    """For each figure that the record can print as a class's cover, how many totals of units over the days of P22 can stand behind it."""
    units = np.arange(1, 20 * DAYS)
    pack = assign.case_packs(units / DAYS, [shelf_class] * len(units))
    return Counter(form(x) for x in (pack / (units / DAYS)).tolist())


@pytest.mark.parametrize("shelf_class", assign.CLASSES)
def test_every_cover_that_can_be_printed_fits_many_totals(shelf_class):
    assert DAYS == 6480 and min(totals_behind(shelf_class, program.nearest).values()) >= 100


def test_on_a_simulated_chain_many_totals_fit_every_cover(tmp_path, monkeypatch):
    """Fifty SKUs with constructed totals. Whoever has the record tries every total for every figure in it."""
    units, classes = np.random.default_rng(5).lognormal(np.log(0.7 * DAYS), 1.0, 50).astype(int).tolist(), ["short"] * 15 + ["medium"] * 15 + ["non_perishable"] * 20
    skus = [{"item": f"i{k}", "mu_bar": u / DAYS, "margin": 0.3, "shelf_class": c, "volume_group": k % 5 + 1} for k, (u, c) in enumerate(zip(units, classes, strict=True))]
    figures = lambda record: [(c, x) for c in assign.CLASSES for key, x in record["by_class"][c]["days_of_cover"].items() if key != "items"]
    printed = {}
    for name, form in (("now", program.nearest), ("with all digits", float)):
        monkeypatch.setattr(program, "nearest", form)
        (tmp_path / name).mkdir()
        shown, _ = run(tmp_path / name, monkeypatch, {"parameters": ROWS, "fitted": {"skus": skus}})
        tried = {c: totals_behind(c, form) for c in assign.CLASSES}
        printed[name] = [tried[c][x] for c, x in figures(shown)]
    assert len(printed["now"]) == 9 and min(printed["now"]) >= 100
    assert 1 in printed["with all digits"]  # so this way of looking does find what is there


def test_skus_by_class_and_volume_group():
    assert program.check(input_c())["skus_by_class_and_volume_group"] == {"short": dict.fromkeys("12345", 1), "medium": dict.fromkeys("12345", 1), "non_perishable": {"1": 2, "2": 1, "3": 1, "4": 1, "5": 1}}
    assert program.check(input_c(classes={9: "non_perishable"}))["skus_by_class_and_volume_group"]["medium"] == {"1": 1, "2": 1, "3": 1, "4": 1, "5": 0}


def run(tmp_path, monkeypatch, table, origin="simulated"):
    """The program on a fit's folder in which no other file can be read, and its open and its closed record."""
    folder, out = tmp_path / "fit", tmp_path / "out"
    (folder / "blobs").mkdir(parents=True)
    out.mkdir()
    (folder / "blobs" / "parameters.json").write_text(json.dumps(table | {"data_origin": origin}))
    (folder / "blobs" / "test_store_parameters.json").write_text("closed")
    monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
    program.main([str(folder)])
    return (json.loads((out / name).read_text()) for name in ("result.json", "blobs/" + fit.WHOLE))


def test_a_small_class_closes_the_others_and_the_halves(tmp_path, monkeypatch):
    shown, whole = run(tmp_path, monkeypatch, input_c(classes={9: "non_perishable"}))
    closed = lambda n: {"items": n, "says": fit.TOO_FEW}
    assert shown["by_class"] == {"short": closed(5), "medium": closed(4), "non_perishable": closed(7)} and shown["top_half_to_bottom_half"] == closed(4)
    assert whole["by_class"]["non_perishable"]["case_pack"]["median"] == 12 and [c["share"] for c in shown["cells"]] == [c["share"] for c in whole["cells"]]


def test_where_it_comes_from_and_what_stands_beside_it(tmp_path, monkeypatch):
    table = input_c()
    shown, _ = run(tmp_path, monkeypatch, table)
    assert shown["data_origin"] == "simulated" and shown["parameters_sha256"] == fit.sha256(tmp_path / "fit" / "blobs" / "parameters.json")
    assert shown["code"]["tree"] == fit.code_version()["tree"] and shown["code"]["p42_share"] == fit.sha256(program.__file__)
    dry, fresh = (shown["sources"][key] for key in ("vandonselaar2007ordering", "broekmeulen2019quantifying"))
    assert dry["case_pack"]["median"] == 12 and dry["weeks_of_cover"]["median"] == 1.28 and dry["days_of_cover_at_six_sales_days_a_week"]["median"] == pytest.approx(7.68)
    assert fresh["top_half_to_bottom_half"] == {"case_pack": 1.47, "shelf_life": 0.6} and fresh["medians"]["all fresh"] == {"case_pack": 4, "shelf_life": 8, "sales_a_day": 1.07}
    assert not any(x["item"] in json.dumps(shown) for x in table["fitted"]["skus"])


def test_real_sales_need_the_storegym_of_this_checkout(tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr(fit, "refuse_stale_files", asked.append)
    run(tmp_path, monkeypatch, input_c(), origin="fitted-M5")
    assert asked == ["fitted-M5"]
