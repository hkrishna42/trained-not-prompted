"""analysis/p42_share.py. Input C and every expected value are worked out by hand in docs/review_responses/T2.5a-expected.md, section 3."""
import json

import pytest

from analysis import p42_share as program
from analysis.calibration import fit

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


def test_packs_and_cover_by_class():
    table = program.check(input_c())["by_class"]
    assert table["short"] == {"items": 5, "case_pack": {"items": 5, "median": 4}, "days_of_cover": {"items": 5, "median": 8}}
    assert table["medium"]["case_pack"] == {"items": 5, "median": 4} and table["medium"]["days_of_cover"]["median"] == pytest.approx(40 / 3)
    assert table["non_perishable"] == {"items": 6, "case_pack": {"items": 6, "p25": 12, "median": 12, "p75": 12}, "days_of_cover": {"items": 6, "p25": 2.25, "median": 3.5, "p75": 5.5}}


def test_the_faster_half_against_the_slower():
    halves = program.check(input_c())["top_half_to_bottom_half"]
    assert halves == {"items": 5, "case_pack": pytest.approx(1.1), "shelf_life": pytest.approx(35 / 69)}
    odd = program.check(input_c(added=[{"item": "i16", "mu_bar": 0.4, "margin": 0.25, "shelf_class": "medium", "volume_group": 1}]))["top_half_to_bottom_half"]
    assert odd == {"items": 5, "case_pack": pytest.approx(1.1), "shelf_life": pytest.approx(34 / 70)}
    assert program.check(input_c(mu={0: 0.3}))["top_half_to_bottom_half"]["shelf_life"] == pytest.approx(46 / 58)  # a tie of SKUs 0 and 7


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
