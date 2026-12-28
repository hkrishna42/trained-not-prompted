"""analysis/source_counts.py on constructed files, by hand (T2.4-expected.md, sections 9 and 12), and on a run of the fit."""
import importlib.util
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

import pytest

from analysis import source_counts
from analysis.calibration import fit

_spec = importlib.util.spec_from_file_location("itemcheck", Path(__file__).resolve().parents[2] / "scripts/ops/itemcheck.py")
itemcheck = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(itemcheck)
small_group = itemcheck.small_group  # the check that a record passes before it goes into git

BAND = {"perishable": [0.25, 0.45], "non_perishable": [0.15, 0.35]}  # a perishable's elasticity lies inside from -4 to -2.22
KINDS = {  # (elasticity, s) with suspect days dropped, and with them kept
    "a": ((-3.0, 0.5), (-3.0, 0.4)), "b": ((-3.0, 0.2), (1.0, 0.4)), "c": ((-3.0, 0.51), (-3.0, 0.4)), "d": ((-1.0, 0.5), (-3.0, 0.1)),
    "e": ((-1.0, 0.6), (-1.0, 0.6)), "f": ((-5.0, 0.1), (-5.0, 0.1)), "g": ((0.5, 0.5), (0.5, 0.5)), "h": ((0.5, 2.0), (0.0, float("inf")))}
MANY = {"a": 3, "b": 2, "c": 1, "d": 5, "e": 4, "f": 2, "g": 2, "h": 2}  # SKUs of each kind: d0 to d4 are precise and at the inelastic edge
PRECISE, ON_DEPT = "with_s_of_0.5_or_less", "rest_on_the_department"


def closed(*items):
    return {**({"items": items[0]} if items else {}), "says": source_counts.CLOSED}


@pytest.fixture
def run(tmp_path, monkeypatch):
    def go(change=lambda record: record, on_dept=("d0", "d1", "e"), told=lambda skus: skus, **many):
        blobs, out = tmp_path / "fit" / "blobs", tmp_path / "out"
        blobs.mkdir(parents=True)
        out.mkdir()
        chosen = {f"{kind}{k}": KINDS[kind] for kind, n in (MANY | many).items() for k in range(n)}
        source = lambda k: [source_counts.rules.source_of(*x[k], BAND["perishable"])["source"] for x in chosen.values()]
        (blobs / "parameters.json").write_text(json.dumps({"data_origin": "simulated", "classification_band": BAND, "fitted": {"skus": [
            {"item": i, "dept": "A", "shelf_class": "short", "beta_tilde": x[0][0], "s": x[0][1], "source": s} for (i, x), s in zip(chosen.items(), source(0), strict=True)]}}))
        (blobs / "estimates.json").write_text(json.dumps({kind: {"A": {"elasticity": {i: [x[k][0], x[k][1] * abs(x[k][0]) if x[k][0] else 0.3] for i, x in chosen.items()}}} for k, kind in enumerate(("primary", "keeps_suspect_days"))}))
        (blobs / "skus.json").write_text(json.dumps(told([{"item": i, "source": s, "s": x[0][1], "rests_on": "department" if i.startswith(on_dept) else "own"} for (i, x), s in zip(chosen.items(), source(0), strict=True)])))
        counts = {kind: fit.count_sources(["short"] * len(chosen), source(k)) for k, kind in enumerate(("primary", "keeps_suspect_days"))}
        (blobs.parent / "result.json").write_text(json.dumps(change({"source_counts": counts})))
        monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
        source_counts.main([str(blobs.parent)])
        return json.loads((out / "result.json").read_text())
    return go


def test_the_record(run):
    """a, b are data; c is weak; d, e lie below the band and f above it; g, h have the wrong sign. d, f and g are precise. b has the wrong sign with the days kept."""
    record = run()
    assert record["outside_the_band"] == {"items": 15, PRECISE: 9}
    assert record["by_source"] == {"edge_inelastic": {"items": 9, PRECISE: 5}, "edge_elastic": closed(2), "wrong_sign": closed(4)}
    assert record["precise_at_the_inelastic_edge"] == {"items": 5, ON_DEPT: 2} and record["data_in_both_fits"] == {"items": 5, "more_than_half": True}
    assert record.keys() == {"metrics", "data_origin", "code", "fit", "parameters_sha256", "estimates_sha256", "skus_sha256", "outside_the_band", "by_source", "precise_at_the_inelastic_edge", "data_in_both_fits"}
    assert record["metrics"] == {"skus": 21} and not small_group(record)


@pytest.mark.parametrize("on_dept,n", [(("e",), 0), (("a", "b"), 0), (("d", "f"), 5)])
def test_how_many_of_the_precise_ones_rest_on_their_department(run, on_dept, n):
    """Only of the precise ones at the inelastic edge is it told."""
    assert run(on_dept=on_dept)["precise_at_the_inelastic_edge"] == {"items": 5, ON_DEPT: n}


@pytest.mark.parametrize("many,says", [
    ({"d": 3, "e": 1}, {"outside_the_band": {"items": 10, PRECISE: 7}, "by_source": {"edge_inelastic": closed(4), "edge_elastic": closed(2), "wrong_sign": closed(4)}, "precise_at_the_inelastic_edge": closed()}),
    ({"d": 3, "e": 4}, {"by_source": {"edge_inelastic": {"items": 7, PRECISE: 3}, "edge_elastic": closed(2), "wrong_sign": closed(4)}, "precise_at_the_inelastic_edge": closed(3)}),
    ({"g": 3, "h": 3}, {"outside_the_band": closed(17), "by_source": {"edge_inelastic": {"items": 9, PRECISE: 5}, "edge_elastic": closed(2), "wrong_sign": {"items": 6, PRECISE: 3}}}),
    ({"g": 4, "h": 0}, {"outside_the_band": closed(15)}),
    ({"d": 0, "e": 0, "f": 0}, {"outside_the_band": closed(4), "precise_at_the_inelastic_edge": {"items": 0, ON_DEPT: 0}}),
    ({"b": 3}, {"data_in_both_fits": {"items": 6, "more_than_half": False}}),
    ({"a": 4, "b": 0}, {"data_in_both_fits": closed(4)})],
    ids=["a small inelastic edge", "few precise ones there", "one small source alone", "all of the small ones precise", "few outside the band", "not most", "few data SKUs"])
def test_what_a_group_of_one_to_four_closes(run, many, says):
    record = run(**many)
    assert {k: record[k] for k in says} == says and not small_group(record)


def test_no_closed_number_can_be_worked_out():
    """All sizes of the three sources up to six and all numbers of precise ones: whoever reads the record is left with two numbers or more
    for each source of one to four SKUs, its own silence counted as something that the record says."""
    left = defaultdict(set)
    for n in itertools.product(range(7), repeat=3):
        for k in itertools.product(*(range(x + 1) for x in n)):
            sizes, precise = (Counter(dict(zip(source_counts.EDGE, x, strict=True))) for x in (n, k))
            record = source_counts.shown(sizes + Counter(data=8), precise, 0, 8)
            assert not small_group(record)
            left[n, json.dumps(record)].add(k)
    for (n, _), ks in left.items():
        assert all(len({k[i] for k in ks}) > 1 for i in range(3) if n[i] in range(1, 5)), n


@pytest.mark.parametrize("told", [lambda skus: skus[:-1], lambda skus: [{**x, "s": 0.4} if x["item"] == "e0" else x for x in skus], lambda skus: [{**x, "source": "weak"} if x["item"] == "e0" else x for x in skus]],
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
    told = json.loads((few.out / "blobs" / "skus.json").read_text())
    sizes, precise = Counter(x["source"] for x in told), Counter(x["source"] for x in told if x["s"] <= 0.5)
    on_dept = sum(x["source"] == "edge_inelastic" and x["s"] <= 0.5 and x["rests_on"] == "department" for x in told)
    says = source_counts.shown(sizes, precise, on_dept, 0)
    assert {k: record[k] for k in says if k != "data_in_both_fits"} == {k: v for k, v in says.items() if k != "data_in_both_fits"} and not small_group(record)
    assert all(record[f"{name}_sha256"] == fit.sha256(few.out / "blobs" / f"{name}.json") for name in ("parameters", "estimates", "skus"))
