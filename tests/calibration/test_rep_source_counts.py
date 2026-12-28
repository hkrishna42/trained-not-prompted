"""analysis/source_counts.py on constructed files, by hand (T2.4-expected.md, sections 9 and 12), and on a run of the fit."""
import json

import pytest

from analysis import source_counts
from analysis.calibration import fit

BAND = {"perishable": [0.25, 0.45], "non_perishable": [0.15, 0.35]}  # a perishable's elasticity lies inside from -4 to -2.22
SKUS = {  # (elasticity, s) with suspect days dropped, and with them kept
    "a": ((-3.0, 0.5), (-3.0, 0.4)), "b": ((-3.0, 0.2), (1.0, 0.4)), "c": ((-3.0, 0.51), (-3.0, 0.4)), "d": ((-1.0, 0.5), (-3.0, 0.1)),
    "e": ((-1.0, 0.6), (-1.0, 0.6)), "f": ((-5.0, 0.1), (-5.0, 0.1)), "g": ((0.5, 0.5), (0.5, 0.5)), "h": ((0.5, 2.0), (0.0, float("inf")))}


@pytest.fixture
def run(tmp_path, monkeypatch):
    def go(change=lambda record: record, on_dept="e", told=lambda skus: skus):
        blobs, out = tmp_path / "fit" / "blobs", tmp_path / "out"
        blobs.mkdir(parents=True)
        out.mkdir()
        source = lambda k: [source_counts.rules.source_of(*x[k], BAND["perishable"])["source"] for x in SKUS.values()]
        (blobs / "parameters.json").write_text(json.dumps({"data_origin": "simulated", "classification_band": BAND, "fitted": {"skus": [
            {"item": i, "dept": "A", "shelf_class": "short", "beta_tilde": x[0][0], "s": x[0][1], "source": s} for (i, x), s in zip(SKUS.items(), source(0), strict=True)]}}))
        (blobs / "estimates.json").write_text(json.dumps({kind: {"A": {"elasticity": {i: [x[k][0], x[k][1] * abs(x[k][0]) if x[k][0] else 0.3] for i, x in SKUS.items()}}} for k, kind in enumerate(("primary", "keeps_suspect_days"))}))
        (blobs / "skus.json").write_text(json.dumps(told([{"item": i, "source": s, "s": x[0][1], "rests_on": "department" if i in on_dept else "own"} for (i, x), s in zip(SKUS.items(), source(0), strict=True)])))
        counts = {kind: fit.count_sources(["short"] * len(SKUS), source(k)) for k, kind in enumerate(("primary", "keeps_suspect_days"))}
        (blobs.parent / "result.json").write_text(json.dumps(change({"source_counts": counts})))
        monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
        source_counts.main([str(blobs.parent)])
        return json.loads((out / "result.json").read_text())
    return go


def test_the_two_counts(run):
    """a, b are data; c is weak; d, e lie below the band and f above it; g, h have the wrong sign. d, f and g are precise."""
    record = run()
    assert record["s_of_0.5_or_less"] == {"items": 8, "data": 2, "weak": 0, "edge_inelastic": 1, "edge_elastic": 1, "wrong_sign": 1}
    assert record["data_in_both_fits"] == 1 and record["metrics"] == {"skus": 8}  # a; b has the wrong sign with the days kept
    assert record.keys() == {"metrics", "data_origin", "code", "fit", "parameters_sha256", "estimates_sha256", "skus_sha256", "s_of_0.5_or_less", "data_in_both_fits", "edge_inelastic_resting_on_the_department"}


@pytest.mark.parametrize("on_dept,all_of_them,precise", [("e", 1, 0), ("de", 2, 1), ("a", 0, 0), ("dfg", 1, 1)])
def test_how_many_at_the_inelastic_edge_rest_on_their_department(run, on_dept, all_of_them, precise):
    """d and e lie there, and only d is precise. What the others rest on is not told."""
    assert run(on_dept=on_dept)["edge_inelastic_resting_on_the_department"] == {"items": all_of_them, "with_s_of_0.5_or_less": precise}


@pytest.mark.parametrize("told", [lambda skus: skus[:-1], lambda skus: [{**x, "s": 0.4} if x["item"] == "e" else x for x in skus], lambda skus: [{**x, "source": "weak"} if x["item"] == "e" else x for x in skus]],
                         ids=["an SKU less", "another standard error", "another source"])
def test_it_stops_if_the_two_closed_files_do_not_belong_together(run, told):
    with pytest.raises(ValueError, match="skus.json"):
        run(told=told)


def test_it_stops_if_its_sources_are_not_the_open_records(run):
    def change(record):
        record["source_counts"]["keeps_suspect_days"]["data"] += 1
        return record
    with pytest.raises(ValueError, match="open record"):
        run(change)


def test_on_a_run_of_the_fit(few, tmp_path, monkeypatch):
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    source_counts.main([str(few.out)])
    record = json.loads((tmp_path / "result.json").read_text())
    precise = [x["source"] for x in few.skus if x["s"] <= 0.5]
    assert record["s_of_0.5_or_less"] == {"items": len(few.skus), **{s: precise.count(s) for s in fit.SOURCES}} and all(record[f"{name}_sha256"] == fit.sha256(few.out / "blobs" / f"{name}.json") for name in ("parameters", "estimates", "skus"))
    told = [x for x in json.loads((few.out / "blobs" / "skus.json").read_text()) if x["source"] == "edge_inelastic" and x["rests_on"] == "department"]
    assert record["edge_inelastic_resting_on_the_department"] == {"items": len(told), "with_s_of_0.5_or_less": sum(x["s"] <= 0.5 for x in told)}
    assert 0 <= record["data_in_both_fits"] <= min(few.result["source_counts"][kind]["data"] for kind in ("primary", "keeps_suspect_days"))
