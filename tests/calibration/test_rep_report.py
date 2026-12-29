"""analysis/calibration_report.py. What has to stand in the report in each case is worked out by hand in
docs/review_responses/T2.4-expected.md, sections 3 and 5 to 13. The records are those of runs on simulated sales, with the case's own counts put in by the
frozen code's functions, so that a record hangs together and closes its small groups as a real one does."""
import copy
import hashlib
import itertools
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import pytest
from test_rep_dispersions import constructed, input_d, one_fit
from test_rep_source_counts import small_group

from analysis import calibration_report as program
from analysis import fitted_dispersions, source_counts
from analysis.calibration import fit

ROOT = Path(__file__).resolve().parents[2]
FULL, MAIN = "R-20261228-124619-500c8e", "R-20261228-130000-000006"  # the fit of the simulated set full-size, and the fit that the report is about
OTHERS = {"study": ("R-20261228-122536-557ff5", "tests.calibration.seldom_t24a"), "recovery-nb": ("R-20261228-121930-0868f9", "analysis.calibration.recovery"),
          "recovery-zinb": ("R-20261228-122040-1b68bc", "analysis.calibration.recovery"), "recovery-changes": ("R-20261228-122224-b03d12", "analysis.calibration.recovery"),
          "recovery-seldom": ("R-20261228-122345-c76fe4", "analysis.calibration.recovery"), "full-size": (FULL, "analysis.calibration.fit")}
CLASSES = ["short"] * 15 + ["medium"] * 15 + ["non_perishable"] * 20
DEPTS = ["FOODS_1"] * 10 + ["FOODS_2"] * 20 + ["FOODS_3"] * 20
PARAMETERS, ESTIMATES, SKUS, OPERATING = "a" * 64, "b" * 64, "c" * 64, json.loads(fit.OPERATING.read_text())
FIRST = "Own-price elasticities are calibrated to the data, pooled within department where the calibration pools, for"
FOURTH = "SKUs whose elasticity counts as calibrated,"


def committed(run):
    return json.loads((ROOT / "results" / run / "result.json").read_text())


BASE = committed(FULL)
CODE = BASE["code"]


def ends(n, up=1.25, down=0.8):
    factors = lambda x: {"median": x if n else None, "p80": x if n else None, "max": x if n else None}
    return {"items": n, "up": factors(up), "down": factors(down), "set_by": {side: {"1.96 s": n, "suspect days": 0, "pooling": 0} for side in ("up", "down")}}


def fitted(sources=None, on_dept=0, floors=(), **parts):
    """The open record of the full-size fit. With `sources`, 50 SKUs in place of its own: their sources, how many `data` SKUs rest on
    their department, and which departments have omega at its floor. `parts` replaces whole parts of the record."""
    record = copy.deepcopy(BASE)
    if sources is not None:
        first = [k for k, s in enumerate(sources) if s == "data"][:on_dept]
        skus = [{"source": s, "shelf_class": c, "dept": d, "rests_on": "department" if k in first else "own"} for k, (s, c, d) in enumerate(zip(sources, CLASSES, DEPTS, strict=True))]
        counts, depts = fit.count_sources(CLASSES, sources), sorted(set(DEPTS))
        n = {name: sum(x["source"] in fit.DRAWN and x["rests_on"] == name for x in skus) for name in ("own", "department")}
        label = {} if sum(n.values()) else {"label": "no statistical calibration envelope: no SKU's elasticity is drawn"}
        record["source_counts"]["primary"], record["not_data_share"] = counts, fit.not_data_share(counts, skus)
        record |= fit.drawn_report(depts, [{"told": {"items": DEPTS.count(d), "omega_at_floor": d in floors}} for d in depts], skus, {name: ends(v) for name, v in n.items()})
        record["envelope"]["elasticity"] = {**ends(sum(n.values())), "more_than_half_rest_on_the_department": 2 * n["department"] > sum(n.values()), **label}
    record |= parts
    record["questions_for_hari"] = fit.questions(record)
    return fit.published(json.loads(json.dumps(record, default=fit.plain)))


def of(data=0, weak=0, edge_inelastic=0, edge_elastic=0, wrong_sign=0):
    """So many SKUs of each source, spread evenly over the classes."""
    each = ["data"] * data + ["weak"] * weak + ["edge_inelastic"] * edge_inelastic + ["edge_elastic"] * edge_elastic + ["wrong_sign"] * wrong_sign
    return [s for k in range(5) for s in each[k::5]]


def sized(table, estimates):
    """What analysis/fitted_dispersions.py writes for these files."""
    record = {"metrics": {"item_stores": len(table["fitted"]["item_stores"])}, "data_origin": "simulated", "code": CODE, "fit": f"results/{MAIN}", "parameters_sha256": PARAMETERS,
              "estimates_sha256": ESTIMATES, **fitted_dispersions.sizes(table["fitted"], estimates)}
    return fit.published(json.loads(json.dumps(record, default=fit.plain)))


def input_a(zero_inflated=True):
    """Section 1's input A, the same in both fits."""
    table = constructed(zero_inflated)
    for x in table["fitted"]["skus"]:
        x["dept"] = {"A": "FOODS_1", "B": "FOODS_2"}[x["dept"]]
    est = one_fit(table)
    return sized(table, {"primary": est, "keeps_suspect_days": est})


def an_error(x, n=50):
    return {"n": n, "mean_error": x, "standard_error": 0.05, "rms_error": 0.3} if n else {"n": 0}


def priced(k, rho):
    """The prices' part for one set: figures that tell the sets and the two fits apart."""
    fit_of = lambda x, wrong: {"elasticity": {"fitted_minus_true": an_error(x), "log_of_fitted_over_true": an_error(-x, 50 - wrong)}, "median_s": x / 2, "departments": {"FOODS_1": {"beta_d": -x, "rho": -2 * x}},
                               "sources": {"data": 50 - wrong, "weak": 0, "edge_inelastic": 0, "edge_elastic": 0, "wrong_sign": wrong}, "plain_size": an_error(x + 0.01, 300), "expected_demand": an_error(x + 0.02, 2100)}
    return {"the truth": {"departments": {"FOODS_1": {"beta_d": -3.0, "rho": rho}}, "sources": {"data": 30, "weak": 0, "edge_inelastic": 15, "edge_elastic": 5, "wrong_sign": 0}},
            "suspect days dropped": fit_of(k + 0.1, 0), "suspect days kept": fit_of(k + 0.2, k)}


def counted(precise=(20, 1, 3), both=6, on_dept=0, sizes=(33, 2, 4), data=11):
    """What analysis/source_counts.py writes. precise, sizes: at the inelastic edge, at the elastic edge, and with the wrong sign."""
    by_source = lambda x: Counter(dict(zip(program.EDGE, x, strict=True)))
    return {"metrics": {"skus": 50}, "data_origin": "simulated", "code": CODE, "fit": f"results/{MAIN}", "parameters_sha256": PARAMETERS, "estimates_sha256": ESTIMATES, "skus_sha256": SKUS,
            **source_counts.shown(by_source(sizes) + Counter(data=data), by_source(precise), on_dept, both)}


def trust(slow=0.2):
    """What sizes_t24.py writes, with a size that comes out too large by `slow` below one unit a day."""
    rows = lambda e: {name: {"item_stores": 40, **{size: {"mean_error": x, "standard_error": 0.05, "rms_error": 0.3} for size in ("k", "plain")}} for name, x in
                      (("0 to 0.5", e), ("0.5 to 1", e), ("1 to 2", 0.02), ("2 to 4", 0.0), ("4 or more", 0.0))}
    a_set = lambda run, stockouts, true, dropped, kept, flagged: {"run": run, "stockouts": stockouts, "share_of_listed_days_flagged": flagged, "item_stores": 200, "plain_size_of_0.5_or_less": {"true": true, "suspect days dropped": dropped, "suspect days kept": kept}}
    five = dict(zip([name for name in OTHERS if name != "study"], ((0, 2, 0.01), (586, 4, 0.03), (0, 0, 0.02), (0, 10, 0.02), (1000, 19, 0.04)), strict=True))
    sets = {name: a_set(OTHERS[name][0], stockouts, few, few, few, flagged) for name, (stockouts, few, flagged) in five.items()}
    for run, name, stockouts, dropped, kept, flagged, e in (("R-20261228-120000-000008", "erratic", 0, 120, 148, 0.12, 0.01), ("R-20261228-120000-000009", "erratic-stockouts", 560, 130, 190, 0.13, -0.3)):
        sets[name] = {**a_set(run, stockouts, 150, dropped, kept, flagged), "by_units_a_day": {"suspect days dropped": rows(slow + 0.1), "suspect days kept": rows(e)}}
    for run, name, flagged, low, half in (("R-20261228-120000-000010", "gaps-random", 0.224, 0.114, 0.02), ("R-20261228-120000-000011", "gaps-low-price", 0.225, 0.748, 0.02)):
        sets[name] = {**a_set(run, 11760, 5, 5, 5, flagged), "gaps": {"gaps": 11760, "gaps_per_series": 21, "share_that_begin_at_a_low_price": low, "share_of_gap_days_with_a_low_price": low / 2,
                                                                     "share_of_low_price_days_in_a_gap": 0.4, "share_of_series_with_more_than_half_of_the_days_in_gaps": half}}
    for k, name in enumerate(("gaps-random", "gaps-low-price", *program.RECOVERIES, "erratic", "erratic-stockouts")):
        sets[name] |= {"share_of_these_in_a_gap": k / 10, "price": priced(k, -3.0 if name in ("gaps-random", "gaps-low-price", "recovery-changes", "recovery-seldom") else None)}
    return {"metrics": {"sets": 9}, "data_origin": "simulated", "code": CODE, "sets": sets, "skus_in_both_sets_with_gaps": {"skus": 50},
            "by_units_a_day": {family: {how: rows(slow) for how in ("suspect days dropped", "suspect days kept")} for family in ("negative binomial", "zero-inflated")}}


def checked(f, mass=(0.123, 0.0004, 0.459), level=(0.2, 0.01, 3.04), corners=(30, 10, 4)):
    """What worldcheck.py and T2.6's run write, for this fit. corners: of the `data` SKUs, how many corners there are in 42 worlds,
    how many SKUs have one, and how many have a SKU-world that is none."""
    counts = f["source_counts"]["primary"]
    n, drawn = {s: counts[s] for s in fit.SOURCES if counts[s]}, sum(counts[s] for s in fit.DRAWN)
    quantiles = lambda items, x: {"items": items, **dict.fromkeys(("p10", "p25", "median", "p75", "p90"), x)}
    of_source = lambda s: (corners[0], corners[1], corners[2]) if s == "data" else (0, 0, n[s])
    corner = {s: {"items": v, "sku_worlds": 42 * v, "corners": a, "share": a / (42 * v), "by_kind": {"corner": {"items": b}, "other": {"items": c}}} for s, v in n.items() for a, b, c in [of_source(s)]}
    masses = lambda names, x: dict(zip(names, x, strict=True))
    record = {"metrics": {"worlds": 42}, "data_origin": f["data_origin"], "code": CODE, "fit": f"results/{MAIN}", **{k: f[k] for k in ("selected", "loadings_floored_at_0", "level_correlation")},
              "beta_tilde": {**quantiles(50, -3.25), "wrong_sign": 0},
              "s": quantiles(50, 0.125), "loading": quantiles(50, 0.375), "truncated_mass": {"items": drawn, **(masses(("mean", "smallest", "largest"), mass) if drawn else {})},
              "departments": [{"dept": d, "items": DEPTS.count(d), "s_d": 0.0625, "drawn": {"items": 5, "sd_of_mean_log_r": 0.0875}} for d in sorted(set(DEPTS))],
              "corners": corner, "too_many_corners": "data" in corner and corner["data"]["share"] > 0.1,
              "static_gain_over_list": {s: {**quantiles(v, 0.0), "by_kind": {"gain": {"items": 0}}} for s, v in n.items()}, "worlds": {"train": 36, "dev": 6, "sha256": {}}}
    worlds = {"metrics": {"worlds": 474}, "code": CODE, "index": {"inputs": {"params": PARAMETERS}},
              "truncated_mass": {"elasticity": {"skus": drawn, **(masses(("mean", "smallest", "largest"), [100 * x for x in mass]) if drawn else {})}, "level": {"skus": 50, **masses(("mean", "smallest", "largest"), level)}}}
    return {"check": fit.published(record), "worlds": worlds}


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A lab of its own: results/ and a ledger that names the runs as the harness does. Nothing but result.json is there, so no other file can be opened."""
    class Home:
        out, extra = tmp_path / "results" / "R-20261229-000000-000000", {}

        def __init__(self):
            self.records = {"fit": fitted(), "sizes": input_a(), "trust": trust(), "counts": counted(), **{name: committed(run) for name, (run, _) in OTHERS.items()}}
            self.runs = {"fit": MAIN, "sizes": "R-20261228-130000-000001", "trust": "R-20261228-130000-000002", "counts": "R-20261228-130000-000005", "check": "R-20261228-130000-000003", "worlds": "R-20261228-130000-000004",
                         **{name: run for name, (run, _) in OTHERS.items()}}
            self.events, self.changed = [], lambda events: events
            self.programs = {"fit": "analysis.calibration.fit", "sizes": "analysis.fitted_dispersions", "trust": "tests.calibration.sizes_t24", "counts": "analysis.source_counts", "check": "analysis.open_check",
                             "worlds": "scripts.worlds", **{name: module for name, (_, module) in OTHERS.items()}}

        def write(self, *arguments, **records):
            """Runs the program on these records and gives the report's text and its result.json."""
            self.records |= records
            for name, record in self.records.items():
                run, blob = self.runs[name], json.dumps(record).encode()
                folder = tmp_path / "results" / run
                folder.mkdir(parents=True, exist_ok=True)
                (folder / "result.json").write_bytes(blob)
                files = {"result.json": {"sha": hashlib.sha256(blob).hexdigest()}, **({"blobs/parameters.json": {"sha": PARAMETERS}, "blobs/estimates.json": {"sha": ESTIMATES}, "blobs/skus.json": {"sha": SKUS}} if name == "fit" else {})}
                cmd = ["env", "UV_NO_EDITABLE=1", "nice", "-n", "15", "uv", "run", "--locked", "python", "-m", self.programs[name], "an argument"]
                self.events += [{"type": "run_start", "ts": "2026-12-28T12:00:00Z", "data": {"run_id": run, "cmd": cmd}},
                                {"type": "run_end", "ts": "2026-12-28T13:00:00Z", "data": {"run_id": run, "exit": 0, "files": files}}]
            ledger = tmp_path / "harness" / "ledger" / "events.jsonl"
            ledger.parent.mkdir(parents=True, exist_ok=True)
            ledger.write_text("".join(json.dumps(e) + "\n" for e in self.changed(self.events)))
            self.out.mkdir(parents=True, exist_ok=True)
            monkeypatch.setenv("HARNESS_RUN_DIR", str(self.out))
            monkeypatch.setenv("HARNESS_INPUTS", ",".join(self.extra.get("inputs", [self.runs[name] for name in self.records])))
            program.main(list(arguments))
            return (self.out / program.REPORT).read_text(), json.loads((self.out / "result.json").read_text())
    return Home()


def of_run(run, kind, **data):
    """Changes this event of a run in the ledger."""
    def change(events):
        return [{**e, "data": {**e["data"], **data}} if e["type"] == kind and e["data"].get("run_id") == run else e for e in events]
    return change


# ---------------------------------------------------------------- 3.1, what it reads and when it stops
def test_it_writes_the_report_and_its_record(home):
    text, record = home.write()
    assert record["report_sha256"] == hashlib.sha256(text.encode()).hexdigest() and record["data_origin"] == "simulated" and record["with_the_check_on_the_worlds"] is False
    assert record["inputs"] == {home.runs[name]: hashlib.sha256((home.out.parent / home.runs[name] / "result.json").read_bytes()).hexdigest() for name in home.records}
    assert sorted(f.name for f in home.out.iterdir()) == [program.REPORT, "result.json"]
    for name in home.records:
        assert f"| {home.runs[name]} | `{home.programs[name]}` | {home.records[name]['code']['commit']} |" in text


def drop(name):
    def change(home):
        home.extra = {"inputs": [run for n, run in home.runs.items() if n in home.records and n != name]}
    return change


def edit(name, *path, value):
    def change(home):
        home.records = copy.deepcopy(home.records)
        table = home.records[name]
        for key in path[:-1]:
            table = table[key]
        table[path[-1]] = value
    return change


def ledger_of(name, kind, **data):
    def change(home):
        home.changed = of_run(home.runs[name], kind, **data)
    return change


def without_its_end(home):
    home.changed = lambda events: [e for e in events if (e["type"], e["data"]["run_id"]) != ("run_end", home.runs["study"])]


def twice(home):
    home.extra = {"inputs": [*[home.runs[n] for n in home.records], home.runs["study"]]}


def with_check(**changes):
    def change(home):
        home.records |= checked(home.records["fit"])
        for name, how in changes.items():
            how(home) if callable(how) else home.records.pop(name)
    return change


@pytest.mark.parametrize("change,says", [
    (without_its_end, "exit 0"), (ledger_of("study", "run_end", exit=1), "exit 0"), (ledger_of("fit", "run_end", files={"result.json": {"sha": "0" * 64}}), "not the file"),
    *((drop(name), name) for name in ("fit", "sizes", "study", "trust", "counts", "recovery-seldom", "full-size")), (twice, "twice"),
    (ledger_of("trust", "run_start", cmd=["python", "-m", "tests.calibration.breaks_t24a"]), "breaks_t24a"), (ledger_of("trust", "run_start", cmd=["ls"]), "ls"),
    (edit("study", "what", value="expected"), "seldom_t24a"), (edit("recovery-nb", "set", value="small"), "small"), (edit("study", "code", "tree", value="0" * 64), "fitting code"),
    (edit("sizes", "parameters_sha256", value="0" * 64), "another fit"), (edit("sizes", "estimates_sha256", value="0" * 64), "another fit"), (edit("trust", "sets", "recovery-nb", "run", value="R-20260101-000000-000000"), "recovery-nb"), (edit("trust", "sets", "full-size", "run", value="R-20260101-000000-000000"), "full-size"),
    (edit("fit", "inputs", "sha256", "operating_t25.json", value="0" * 64), "operating_t25.json"), (with_check(check=None), "go together"), (with_check(worlds=None), "go together"),
    (with_check(x=edit("check", "fit", value="R-20260101-000000-000000")), "another fit"), (with_check(x=edit("worlds", "index", "inputs", "params", value="0" * 64)), "another fit"),
    (edit("trust", "by_units_a_day", "zero-inflated", "suspect days dropped", "0 to 0.5", "plain", "mean_error", value=-0.1), "too large"),
    (edit("trust", "sets", "full-size", "plain_size_of_0.5_or_less", "true", value=20), "0.5 or below"), (lambda home: home.records["trust"]["sets"].pop("erratic"), "very erratic"),
    (lambda home: home.records["trust"]["sets"].pop("gaps-random"), "many gaps"), (edit("counts", "parameters_sha256", value="0" * 64), "another fit"), (edit("counts", "estimates_sha256", value="0" * 64), "another fit"), (edit("counts", "skus_sha256", value="0" * 64), "another fit"),
    (edit("study", "drawn_skus_with_omega_held", "weak", "any omega", "coverage95", value=0.95), "weak"), (edit("study", "drawn_skus", "data and weak", "any omega", "mean_error", value=0.2), "steep"),
    (edit("study", "estimated", "own", "log", "coverage95", value=0.95), "own prices"), (edit("study", "estimated", "own", "log", "coverage95", value=0.8), "own prices")])
def test_it_stops_and_writes_nothing(home, change, says):
    change(home)
    with pytest.raises(ValueError, match=says):
        home.write()
    assert not list(home.out.iterdir())


def test_the_words_on_the_failed_study_hold_only_while_it_fails(home):
    """One of its two limits missed is a failure still."""
    edit("study", "estimated", "department", "log", "coverage95", value=0.9)(home)
    assert "held the true value for 90.0%" in home.write()[0]
    (home.out / program.REPORT).unlink()
    edit("study", "estimated", "department", "log", "rms_z", value=1.5)(home)
    home.events.clear()
    with pytest.raises(ValueError, match="criterion"):
        home.write()
    assert not (home.out / program.REPORT).exists()


def recorded(home):
    """The same runs, as if the fit had read recorded sales."""
    home.records = {name: {**r, "data_origin": "fitted-M5"} if name in ("fit", "sizes") else r for name, r in home.records.items()}


def a_decision(**changes):
    data = {"id": "D-9999", "task": "T2.4", "title": "the selected specification"}
    return {"type": "decision", "ts": changes.pop("ts", "2026-12-28T14:00:00Z"), "data": {**data, **changes}}


@pytest.mark.parametrize("event,arguments", [(None, []), (None, ["--decision", "D-9999"]), (a_decision(task="T2.5"), ["--decision", "D-9999"]), (a_decision(ts="2026-12-28T12:30:00Z"), ["--decision", "D-9999"])],
                         ids=["none given", "not in the ledger", "another task's", "older than the end of the fit"])
def test_a_fit_of_recorded_sales_needs_the_decision_on_its_specification(home, event, arguments):
    recorded(home)
    home.events += [event] if event else []
    with pytest.raises(ValueError, match="decision"):
        home.write(*arguments)
    assert not list(home.out.iterdir())


# ---------------------------------------------------------------- 3.2, the first line
def test_a_report_on_simulated_sales_says_so_in_its_first_line(home):
    text, _ = home.write()
    assert text.splitlines()[0] == "# Everything in this report is simulated. It tries out the report's generator and says nothing about M5."


def test_a_report_on_recorded_sales(home):
    recorded(home)
    home.events.append(a_decision())
    text, record = home.write("--decision", "D-9999")
    assert text.splitlines()[0] == "# Calibration report: the demand model fitted to the M5 sales (T2.4)" and record["data_origin"] == "fitted-M5" and "D-9999" in text
    for block in text.split("\n"):
        if "imulated" in block:  # each such line is about the runs on simulated sales, or about the simulator's own worlds
            assert any(word in block for word in ("imulated set", "imulated sales", "imulated price response", "imulated case", "imulated stores", "imulated demand")), block


# ---------------------------------------------------------------- 3.3, figures in print
@pytest.mark.parametrize("table,printed", [({"items": 7, "share": 0.041}, "4.1%"), ({"items": 7, "share": 0.0}, "less than 0.05%"), ({"items": 0, "share": 0.0}, "none"), ({"share": 0.0}, "less than 0.05% or none"),
                                           ({"items": 3, "says": fit.TOO_FEW}, "not shown"), ({"says": fit.TOO_FEW}, "not shown"), ({"items": 0, "says": fit.TOO_FEW}, "none"), ({"share": 0.19}, "19.0%")])
def test_a_share_in_print(table, printed):
    assert program.share(table) == printed


@pytest.mark.parametrize("factor,printed", [(1.254, "1.25"), (math.exp(700), "no end"), (math.exp(-700), "no end"), (0.0, "no end"), (0.8, "0.80"), (None, "none")])
def test_an_end_of_an_envelope_in_print(factor, printed):
    assert program.end(factor) == printed


def test_a_figure_that_a_record_lacks_without_saying_why_stops_the_report():
    assert program.cell({"items": 3, "says": fit.TOO_FEW}, "largest") == "not shown" and program.cell({"share": 0.1}, "items") == "not shown"
    with pytest.raises(ValueError, match="largets"):
        program.cell({"items": 9, "largest": 1}, "largets")


# ---------------------------------------------------------------- 3.4, the sentences on the elasticities
def test_at_or_below_half(home):
    text, _ = home.write(fit=fitted(of(30, 4, 9, 5, 2)))
    assert (f"{FIRST} 30 of the 50 SKUs: their estimates lie inside the assumed margin band and are at least about twice their standard error. For the other 20, the elasticity is an assumption. "
            "16 estimates fell outside the band or had the wrong sign, and are set at its edge. 4 lay inside it but were less precise, and are set at the estimate.") in text
    assert "of the 50 SKUs, elasticity is an assumption" not in text and FOURTH not in text


def test_exactly_half_is_not_more_than_half(home):
    sources = (["data"] * 8 + ["edge_inelastic"] * 7) + (["data"] * 7 + ["edge_elastic"] * 8) + (["data"] * 10 + ["edge_elastic"] * 10)
    text, record = home.write(fit=fitted(sources))
    assert f"{FIRST} 25 of the 50 SKUs" in text and "of the 50 SKUs, elasticity is an assumption" not in text and record["questions_for_hari"]["sources"] is False
    assert "| all | 50 | 50.0% | no |" in text and "| not perishable | 20 | 50.0% | no |" in text


SECOND = ("of the 50 SKUs, elasticity is an assumption, and the paper's pricing findings rest on that assumption. We take an elasticity from the data only if its estimate lies inside our assumed margin band "
          "and is precise, that is, at least about twice its standard error. ")


@pytest.mark.parametrize("sources,n", [((["data"] * 8 + ["edge_inelastic"] * 7) + (["data"] * 7 + ["edge_elastic"] * 8) + (["data"] * 9 + ["edge_elastic"] * 11), 26),
                                       (["data"] * 17 + ["edge_elastic"] * 13 + ["data"] * 9 + ["edge_elastic"] * 11, 24)], ids=["over all", "in one class only"])
def test_above_half(home, sources, n):
    text, record = home.write(fit=fitted(sources))
    assert f"For {n} {SECOND}" in text and FIRST not in text and record["questions_for_hari"]["sources"] is True
    assert f"| all | 50 | {2 * n}.0% | {'**yes**' if n > 25 else 'no'} |" in text and "| not perishable | 20 | 55.0% | **yes** |" in text


@pytest.mark.parametrize("sources,on_dept,says", [
    (of(30, 4, 9, 5, 2), 7, ("Of the 30 SKUs whose elasticity counts as calibrated, 7 take it mainly from the other items of their department. Their standard errors treat the spread between items as known "
     "and are probably too small, so for them an estimate of twice its standard error is weaker evidence than it looks.")),
    (of(3, 0, 47), 0, "Of the 3 SKUs whose elasticity counts as calibrated, some may take it mainly from the other items of their department."), (of(0, 0, 50), 0, None)])
def test_the_fourth_sentence(home, sources, on_dept, says):
    text, _ = home.write(fit=fitted(sources, on_dept))
    assert says in text if says else FOURTH not in text


THIRD = "SKUs set at a band edge, the nominal worlds carry no uncertainty in elasticity at all."


def test_the_third_sentence_waits_for_the_worlds(home):
    f = fitted(of(30, 4, 9, 5, 2))
    before, _ = home.write(fit=f)
    assert THIRD not in before and "third fixed sentence" in before and "of the stated uncertainty" not in before
    after, record = home.write(**checked(f))
    assert f"For the 16 {THIRD} For the others, they leave out 12.3% (less than 0.05% to 45.9%) of the stated uncertainty." in after
    assert "For demand levels, the nominal worlds leave out 0.2% (less than 0.05% to 3.0%) of the stated uncertainty." in after and "train and dev worlds only" in after
    assert record["with_the_check_on_the_worlds"] is True


def test_without_a_drawn_sku_the_third_sentence_ends_early(home):
    f = fitted(of(0, 0, 50))
    text, _ = home.write(fit=f, **checked(f))
    assert f"For the 50 {THIRD}" in text and "For the others" not in text


# ---------------------------------------------------------------- 3.5, the envelope
HALF = "More than half of the SKUs behind the elasticity envelope rest on their department"


def test_the_envelope_with_five_or_more_drawn(home):
    text, _ = home.write(fit=fitted(of(30, 4, 9, 5, 2), 17))
    assert "| Elasticity, all SKUs that are drawn | 34 | 1.25 | 1.25 | 1.25 | 0.80 | 0.80 | 0.80 |" in text and HALF not in text
    assert "The ends over the SKUs that rest on their own prices are no corrected envelope." in text and "`set_by` counts which part sets the width of each SKU." in text


def test_more_than_half_rest_on_their_department(home):
    text, record = home.write(fit=fitted(of(30, 4, 9, 5, 2), 18))
    assert f"{HALF}, and their standard errors are probably too small." in text and record["questions_for_hari"]["drawn_skus"] is True


def test_the_questions_say_what_they_leave_out(home):
    """The fit's code asks a department whether its spread is at its floor only if it has five items or more."""
    drawn = lambda n: fit.drawn_report(["A"], [{"told": {"items": n, "omega_at_floor": True}}], [{"dept": "A", "source": "data", "rests_on": "own"}] * n, {})["drawn_skus_by_omega"]["by_dept"]["at_its_floor"]["drawn_skus"]
    assert (drawn(5), drawn(4)) == (5, 0)
    assert ('Added after the read: the answers count small groups too, but for one part. Whether a spread is at its floor is not asked of a department with one to four items (6.2), so a "no" on the drawn SKUs does not cover '
            "that. There calibration-analyst looks in the fit's closed file, and the answer goes to the lead and the integrity-auditor only.") in part(home.write()[0], "## 11.", "## 12.")


def test_what_no_end_means(home):
    means = 'Added after the read: "no end" means that another of these estimates is zero or above for so many of the SKUs that nothing bounds the size of the elasticity from below.'
    f = fitted(of(30, 4, 9, 5, 2))
    assert means not in home.write(fit=f)[0]
    f["envelope"]["elasticity"]["down"]["p80"] = 0.0
    assert means in part(home.write(fit=f)[0], "### 6.4", "### 6.5")


def test_with_one_to_four_drawn_no_end_is_given(home):
    text, _ = home.write(fit=fitted(of(2, 1, 47)))
    assert "3 SKUs are drawn" in text and "T2.6 waits for Hari's word (D-0334)" in text and "| Elasticity, " not in text


def test_with_none_drawn_there_is_no_envelope(home):
    text, _ = home.write(fit=fitted(of(0, 0, 50)))
    assert "no statistical calibration envelope: no SKU's elasticity is drawn" in text and "| Elasticity, " not in text and "T2.6 waits for Hari" not in text


# ---------------------------------------------------------------- 3.6, the two signs
def correlation(**largest):
    return {d: {"items": DEPTS.count(d), "mean_pairwise": {}, "largest": largest.get(d, 0.01)} for d in sorted(set(DEPTS))}


def lifts(largest, items=9):
    one = {"items": 1, "days": 30, "units": 1, "expected": 1}
    return {"0.50 to 0.70": {"items": items, "median_lift": 3.0, "largest_lift": largest, "the_largest": one} if items else {"items": 0, "says": "the data hold no comparison"},
            "below 0.50": {"items": 0, "says": "the data hold no comparison"}}


@pytest.mark.parametrize("largest,there", [(0.0143, False), (0.1, False), (0.1001, True)])
def test_the_first_sign(home, largest, there):
    text, record = home.write(fit=fitted(level_correlation=correlation(FOODS_2=largest), deep_discounts=lifts(5.99)))
    assert record["signs"] == {"level_correlation": there, "largest_lift": False} and f"| FOODS_2 | {largest:.4f} | more than 0.1 | {'**yes**' if there else 'no'} |" in text


@pytest.mark.parametrize("largest,there", [(5.99, False), (6.0, True), (8.0, True), (12.0, True)])
def test_the_second_sign(home, largest, there):
    text, record = home.write(fit=fitted(deep_discounts=lifts(largest)))
    assert record["signs"]["largest_lift"] is there and f"| 9 | {largest:.2f} | 6 or more, beside the simulator's cap of 8 | {'**yes**' if there else 'no'} |" in text
    assert "| Items with at least 28 such days | Largest lift |" in text and "no evidence by itself and no reason to change the fit" in text  # D-0445, point 1


ONLY = "The answer goes to the lead and the integrity-auditor only"  # of section 8; section 11 says "the answer goes"


def test_a_closed_sign_is_left_to_the_closed_file(home):
    small = correlation() | {"FOODS_1": {"items": 4, "mean_pairwise": {}, "largest": 0.5}}
    text, record = home.write(fit=fitted(level_correlation=small, deep_discounts=lifts(7.0, items=3)))
    assert record["signs"] == {"level_correlation": None, "largest_lift": None} and ONLY in text and "0.5000" not in text
    text, record = home.write(fit=fitted(level_correlation=small | {"FOODS_2": {"items": 20, "mean_pairwise": {}, "largest": 0.2}}, deep_discounts=lifts(5.0)))
    assert record["signs"] == {"level_correlation": True, "largest_lift": False}


def test_no_comparison_is_no_answer(home):
    text, record = home.write(fit=fitted(deep_discounts=lifts(None, items=0)))
    assert record["signs"]["largest_lift"] is None and "the data hold no comparison" in text and "neither there nor ruled out" in text and ONLY not in text


# ---------------------------------------------------------------- 3.7, dispersions
@pytest.mark.parametrize("floored,says,asked", [(0, "None of the 300 item-stores", False), (15, "15 of the 300 item-stores (5.0%)", False), (16, "16 of the 300 item-stores (5.3%)", True)])
def test_the_floor(home, floored, says, asked):
    limits = {"train_and_dev": {"item_stores": 300, "floored": floored, "capped": 0}, "holdout": {"items": 0, "item_stores": 0, "score_at_k_min": None, "score_at_k_hat": None}}
    text, record = home.write(fit=fitted(dispersion_limits=limits))
    assert says in text and record["questions_for_hari"]["dispersion"] is asked and "On the held-out days" not in text


@pytest.mark.parametrize("items,says", [(6, "On the held-out days the 9 item-stores below the floor in the selection fit (6 items) score -2.5000 at the floor and -2.2500 at their fitted size."),
                                        (3, "On the held-out days the score of the item-stores below the floor is not shown.")])
def test_the_holdout_score_below_the_floor(home, items, says):
    limits = {"train_and_dev": {"item_stores": 300, "floored": 9, "capped": 0}, "holdout": {"items": items, "item_stores": 9, "score_at_k_min": -2.5, "score_at_k_hat": -2.25}}
    assert says in home.write(fit=fitted(dispersion_limits=limits))[0]


@pytest.mark.parametrize("limit,printed", [(2, "about 50% to 75%"), (0.5, "about 25% to 50%"), (0.4, "at most about 10%"), (9, "at least about 90%")])
def test_what_share_is_at_or_below_a_size(limit, printed):
    assert program.about(input_a()["plain_size"]["suspect days dropped"], limit) == printed


def test_of_five_values_only_the_median_is_known():
    assert [program.about({"items": 5, "median": 1.0}, limit) for limit in (0.5, 1)] == ["at most about 50%", "at least about 50%"]


def test_the_sizes_stand_beside_the_two_that_decisions_assume(home):
    text, _ = home.write()
    assert "About 50% to 75% of the item-stores have a plain size of 2 or less" in text and "about 25% to 50% one of 0.5 or less" in text
    assert all(f"| All | {how} | 10 | 0.50 | 0.50 | 0.75 | 5.25 | 8.10 |" in text for how in ("dropped", "kept")) and "| FOODS_1 | 5 | 1.90 | 3.25 | 5.50 | 7.75 | 9.10 |" in text
    nb = {**BASE["selected"], "spec": {**BASE["selected"]["spec"], "zero_inflated": False}}
    text, _ = home.write(fit=fitted(selected=nb), sizes=input_a(zero_inflated=False))
    assert "About 50% to 75% of the item-stores have a size of 2 or less" in text and "at most about 10% one of 0.5 or less" in text and "plain size" not in text.split("## 7.")[1].split("## 8.")[0].lower()
    assert "the size is that of the negative binomial with the same mean and variance" in text and "| 0 to 0.5 | 40 | +0.200 ± 0.050 | 0.30 | +0.200 ± 0.050 | 0.30 |\n" in text


def section_7(home, **change):
    text = home.write(sizes=sized(*input_d(**change)))[0]
    return text.split("## 7.")[1].split("## 8.")[0], text.split("## 1.")[1].split("## 2.")[0], text.split("## 10.")[1].split("## 11.")[0]


def test_both_fits_in_print(home):
    """Input D of section 6: the two fits' sizes, the two ratios and the three shares."""
    text, _, _ = section_7(home)
    for row in ("| All | dropped | 15 | 0.50 | 0.50 | 1.00 | 4.00 | 4.00 |", "| All | kept | 15 | 0.17 | 0.50 | 0.58 | 1.00 | 4.00 |", "| Short life | kept | 5 | 0.17 | 0.17 | 0.58 | 1.00 | 1.00 |",
                "| 4 or more units a day | dropped | 5 | 4.00 | 4.00 | 4.00 | 4.00 | 4.00 |", "| 4 or more units a day | kept | 5 | 0.67 | 0.67 | 2.33 | 4.00 | 4.00 |", "| 0.5 to 1 units a day | kept | 0 | none | none | none | none | none |",
                "| All | c | 15 | 1.00 | 1.00 | 1.00 | 2.00 | 2.00 |", "| Perishable, under 2 units a day | c | 5 | 1.00 | 1.00 | 1.50 | 2.00 | 2.00 |", "| Perishable, under 2 units a day | the mean | 5 | 0.50 | 0.50 | 0.75 | 1.00 | 1.00 |",
                "| Perishable, under 2 units a day | 25.0% | 10.0% |", "| Perishable, 2 units a day or more | 25.0% | 40.0% |", "| Not perishable | none | none |"):
        assert row in text, row
    assert "About 50% to 75% of the item-stores have a plain size of 2 or less" in text  # the worlds' sizes; of the other fit's it is 75% to 90%


@pytest.mark.parametrize("change,says,never", [
    ({}, ["**It does not fire.**", "The ratio of c has a median of 1.00 over all item-stores and of 1.50 over the perishable ones that sell less than 2 units a day.",
          "have a ratio of 1.10 or more are 25.0% of the perishable item-stores and hold 10.0% of their expected sales value at list", "pass at least one of the two limits by themselves", "real stockouts are the likelier reason"], ["It fires", "looks away"]),
    ({"price": 1.01}, ["**It fires.** The two fits differ where it matters. That does not say which of them is right.", "a second time", "exploratory", "25.0% of the perishable item-stores and hold 10.1%"], ["does not fire"]),
    ({"unchanged": [("a4", "S1")]}, ["**It does not fire.**", "The two shares of those with a ratio of 1.10 or more are not shown", "real stockouts"], ["and hold"]),
    ({"unchanged": [("a4", "S1")], "price": 10.0}, ["**It fires.**", "The two shares of those with a ratio of 1.10 or more are not shown"], ["and hold"]),
    ({"changed": [("b0", "S2")]}, ["**It does not fire.**", "looks away from where the two fits differ, which D-0445 names as a sign against it"], ["It fires"]),
    ({"unchanged": [(f"{g}{i}", "S1") for g in "ab" for i in range(5)]}, ["**It does not fire.**", "None of the perishable item-stores that sell less than 2 units a day has a ratio of 1.10 or more."], ["of the two limits by themselves", "looks away", "and hold"])],
    ids=["on both limits", "above one", "closed", "closed, and it fires", "more fast than slow", "the same in both fits"])
def test_the_trigger_in_print(home, change, says, never):
    text, summary, _ = section_7(home, **change)
    assert all(s in text for s in says) and not any(s in text for s in never)
    assert f"The trigger of D-0445 {'fires' if any('It fires' in s for s in says) else 'does not fire'}" in summary


def test_the_closed_places_of_both_fits_are_listed(home):
    text, _, left_out = section_7(home, unchanged=[("a4", "S1")])
    assert "| Perishable, under 2 units a day | not shown | not shown |" in text and "`ratio_of_c_1.10_or_more.perishable, under 2 units a day`" in left_out


# ---------------------------------------------------------------- 3.8, what is missing, left out or asked
def test_what_is_missing_before_the_check_and_what_stands_there_after_it(home):
    f = fitted(of(30, 4, 9, 5, 2))
    before = home.write(fit=f)[0].split("## 9.")[1].split("## 10.")[0]
    assert all(word in before for word in ("corner", "static gain", "truncated mass", "loadings", "signed estimates", "spread of the draws", "G2 cannot pass"))
    after = home.write(**checked(f))[0].split("## 9.")[1].split("## 10.")[0]
    assert "36 train and 6 dev worlds" in after and "| `data` | 30 | 10 | 2.4% |" not in after  # 4 SKUs have no SKU-world but corners: closed
    assert "10 of the 30 `data` SKUs have a corner in some world" in after and "not more than 10%" in after and "cannot" not in after


@pytest.mark.parametrize("corners,row,answer", [((126, 10, 30), "| `data` | 30 | 10 | 10.0% |", "not more than 10%"), ((127, 10, 30), "| `data` | 30 | 10 | 10.1% |", "**more than 10%**"), ((0, 0, 30), "| `data` | 30 | none | none |", "None of the 30 `data` SKUs has a corner in any world")])
def test_the_ten_percent_test_of_the_corners(home, corners, row, answer):
    f = fitted(of(30, 4, 9, 5, 2))
    records, arguments = checked(f, corners=corners), []
    if corners[0] == 127:
        records, arguments = records | fired_runs(home), ["--deviation", "D-0538"]
    text, _ = home.write(*arguments, fit=f, **records)
    assert row in text and answer in text and ("which Hari approved (event 77)" in text) == bool(arguments)


def fired_runs(home):
    """The runs of D-0534 and D-0536 and Hari's note, with the figures that T2.6e-deviation.md prints."""
    home.runs |= {"limits": "R-20261228-130000-000012", "gain": "R-20261228-130000-000013", "spread": "R-20261228-130000-000014"}
    home.programs |= {"limits": "analysis.corner_limits", "gain": "analysis.static_gain", "spread": "analysis.draw_spread"}
    home.events.append({"type": "note", "actor": "hari", "seq": 77, "ts": "2026-12-29T00:00:00Z", "data": {"text": "I approve the deviation of D-0538."}})
    rows = [{"corners": 30.4, "mean_truncated_mass": 1.2}, {"corners": 8.5, "mean_truncated_mass": 31.9}]
    return {"limits": {"code": CODE, "fit": f"results/{MAIN}", "by_limit": rows}, "gain": {"code": CODE, "fit": f"results/{MAIN}", "metrics": {"mean": 0.1, "largest": 0.49}},
            "spread": {"code": CODE, "fit": f"results/{MAIN}", "metrics": {"worlds": 36}, "dept": "FOODS_3", "within": True, "expected": 0.0912}}


def test_the_paragraph_on_the_deviation_is_the_pages():
    page = (ROOT / "docs" / "review_responses" / "T2.6e-deviation.md").read_text().split("## 2. What the paper says")[1].split("## 3.")[0]
    quoted = " ".join(line[1:].strip() for line in page.splitlines() if line.startswith(">"))
    r = {"check": {"corners": {"data": {"share": 153 / 462}}, "metrics": {"worlds": 42}}, "fit": {"source_counts": {"primary": {"items": 50, "data": 11, "edge_inelastic": 33, "wrong_sign": 4}}},
         "limits": {"by_limit": [{"corners": 30.4, "mean_truncated_mass": 1.2}, {"corners": 8.5, "mean_truncated_mass": 31.9}]}, "gain": {"metrics": {"mean": 0.1, "largest": 0.49}}}
    assert program.the_deviation(r) == quoted


def test_the_four_remarks_and_the_answered_question(home):
    home.events.append({"type": "answer", "actor": "lead", "seq": 88, "ts": "2026-12-29T00:00:00Z", "data": {"id": "Q-043", "text": "a"}})
    text, _ = home.write("--answered", "Q-043")
    part = lambda n: text.split(f"## {n}. ")[1].split(f"## {n + 1}. ")[0]
    assert "it bears on estimates that rest on their department" in part(1) and "which way the departures go" in part(4)
    assert "the number itself is withheld (D-0497)" in part(6) and "`data` in both fits (D-0497)" in part(10)
    assert all("Hari has answered it (Q-043, event 88)" in part(n) for n in (1, 11))
    with pytest.raises(ValueError, match="nothing that settles"):
        home.write("--answered", "Q-999")


def test_the_check_is_read_from_the_open_record_only(home):
    f = fitted(of(30, 4, 9, 5, 2))
    home.programs["check"] = "analysis.calibration.worldcheck"
    with pytest.raises(ValueError, match="open record"):
        home.write(fit=f, **checked(f))


def test_the_draws_table_has_no_number_of_skus_for_a_department_closed_as_a_whole(home):
    f = fitted(of(30, 4, 9, 5, 2))
    records = checked(f, corners=(0, 0, 30))
    records["check"]["departments"][1] = {"dept": "FOODS_2", "items": 4, "says": fit.TOO_FEW}
    nine = part(home.write(fit=f, **records)[0], "## 9.", "## 10.")
    assert "| Department | In the draws | `s_d` |\n" in nine and "| FOODS_2 | not shown | not shown |\n" in nine and "Drawn SKUs" not in nine


def test_the_repairs_of_t26es_first_round(home):
    """Expected by hand: 30 `data` SKUs in 42 worlds are 1,260 SKU-worlds, 127 corners are 10.1%, and at an expected 30.4% the
    standard error of independent draws is sqrt(0.304 x 0.696 / 1260) = 1.3 points."""
    f = fitted(of(30, 4, 9, 5, 2))
    f["holdout_checks"]["residual_autocorrelation"] = dict(DAYS_APART)
    text, _ = home.write("--deviation", "D-0538", fit=f, **(checked(f, corners=(127, 10, 30)) | fired_runs(home)))
    part = lambda n: text.split(f"## {n}. ")[1].split(f"## {n + 1}. ")[0]
    assert "- Added after the review: written on 29 December 2026, with the result of the check known" in part(1)
    assert "that does not make their standard errors safe" in part(1) and "(6.1 to 6.3)" in part(1) and "probably too small too" in part(1)
    assert "both measured in each day's own spread" in part(4) and "does not show that total units were lower" in part(4)
    nine = part(9)
    assert "expects 30.4% of the `data` SKU-worlds to be corners, and the written worlds have 10.1%" in nine
    assert "1,260 SKU-worlds were independent, the standard error would be 1.3 points. They are not independent" in nine
    assert "lies in the range that holds 95% of such figures over 36 worlds" in nine and "It does. Step 4 gives 0.091. " in nine
    assert "each a share of that SKU's own static profit at list" in nine and nine.count("has no gain by construction") == 1
    assert "the row on `s_i` is over all" in nine
    assert "Added after the review: of these, 0 lie above zero" in nine
    assert "- how many SKUs of each department are drawn\n" in part(10) and "- how many items of each department had a price that moved\n" in part(10)
    assert "Added after the review: the number itself is withheld (D-0497)." in part(6)
    assert "Added after the review: four more fits" in part(12)


def test_no_one_sided_lean_stands_without_d_0580(home):
    """D-0580: the two quoted sentences keep their words and have the lab's reading beside them; the report's own claims no direction."""
    text = home.write(fit=reviewed())[0]
    five, six = part(text, "## 5.", "## 6."), part(text, "### 6.1", "### 6.2")
    for section, quoted in ((five, "in the direction of H1 and H2 if those are the trained policies."), (six, "can favour the arms that price most.")):
        beside = section.split(quoted)[1]
        assert "The lab's present reading of the words quoted here on which arms gain" in beside and "no net lean follows from them. D-0580 drafts" in beside
    assert "the lean is towards H1 and H2" not in text


def test_a_failed_check_of_the_draws_is_said_and_gives_no_figure(home):
    f = fitted(of(30, 4, 9, 5, 2))
    records = checked(f, corners=(127, 10, 30)) | fired_runs(home)
    records["spread"] = {"code": CODE, "fit": f"results/{MAIN}", "metrics": {"worlds": 36}, "dept": "FOODS_3", "within": False}
    nine = part(home.write("--deviation", "D-0538", fit=f, **records)[0], "## 9.", "## 10.")
    assert "It does not: **the check failed.**" in nine and "Step 4 gives" not in nine
    assert "A right draw would fail it once in 20 times." in nine and "it cannot show whether loadings as small as most of those in the table above were applied. It uses the function that also drew the worlds" in nine


def places(x, path=()):
    """Every closed place of a record, found without the program's own search."""
    if isinstance(x, dict) and x.get("says") == fit.TOO_FEW:
        yield path
    for key, v in x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ():
        yield from places(v, (*path, v.get("dept", "[]") if isinstance(x, list) and isinstance(v, dict) else key))


def test_every_closed_place_of_a_fit_with_small_departments_is_listed(home, few):
    record = json.loads((few.out / "result.json").read_text())
    home.records["fit"] = record
    text, told = home.write(sizes={**input_a(), "k": {"items": 10, "median": 1.0, "by_dept": {"FOODS_2": {"items": 4, "says": fit.TOO_FEW}}, "by_class": {}}})
    left_out = text.split("## 10.")[1].split("## 11.")[0]
    closed = {".".join(map(str, p)) for p in places(record)}
    assert len(closed) > 40 and all(f"`{p.split('.by_kind.')[0]}`" in left_out for p in closed) and "`k.by_dept.FOODS_2`" in left_out
    assert "deviations table (T7.1a)" in left_out and "env_spec 5.3, item 6" in left_out and "env_spec 5.3, item 2" in left_out
    assert "2 departments with one to four items are left out" in text and "| FOODS_2 | 4 | not shown |" in text and told["closed_places"] == len({p.split(".by_kind.")[0] for p in closed}) + 1


def test_the_largest_lift_is_always_among_them(home):
    left_out = home.write()[0].split("## 10.")[1].split("## 11.")[0]
    assert "days" in left_out and "units expected" in left_out and "`deep_discounts.0.50 to 0.70.the_largest`" in left_out and "env_spec 5.3, item 6" in left_out


def test_the_five_questions(home):
    text, record = home.write(fit=fitted(of(30, 4, 9, 5, 2), floors=("FOODS_1",)))
    asked = text.split("## 11.")[1].split("## 12.")[0]
    assert [line.split("|")[-2].strip() for line in asked.splitlines() if line.startswith("| ")][1:] == ["no", "no", "**yes**", "no", "no"]
    assert record["questions_for_hari"] == dict.fromkeys(("sources", "sources_counted_again", "drawn_skus", "dispersion", "markdowns"), False) | {"drawn_skus": True}
    row = next(line for line in asked.splitlines() if "**yes**" in line)
    assert all(reason in row for reason in ("More than half", "at its floor", "one to four")) and "FOODS_1" not in asked


@pytest.mark.parametrize("chosen,says", [(50, None), (47, "3 fewer than planned")])
def test_a_shortfall_is_a_deviation(home, chosen, says):
    text, _ = home.write(fit=fitted(items={"foods": 1000, "listed_throughout": 400, "chosen": chosen, "shortfall": 50 - chosen}))
    assert (f"{says}, which is a deviation (protocol 12)" in text) if says else ("fewer than planned" not in text)


# ---------------------------------------------------------------- 3.9, in every report
def test_what_every_report_says(home):
    text, _ = home.write()
    summary, study = text.split("## 1.")[1].split("## 2.")[0], text.split("### 6.3")[1].split("### 6.4")[0]
    assert "82.5%" in summary.split("\n- ")[0] + summary.split("\n- ")[1] and "At least 87%" in summary  # the failed check is the first point of the summary
    points = ["held the true value for 82.5% (standard error 0.8 points, 600 departments), and the root mean square z was 2.59. At least 87% and at most 1.7 had been asked, so the criterion failed. This is no lower bound:",
              "For the items that a world draws it was 86.8% (standard error 0.7 points, 588 departments) and 2.19. Both fall short of the nominal values.",
              "Where the spread between the items of a department was estimated at its floor, it was 41.6% (standard error 4.1 points, 18 departments).",
              "With the spread held at its true value it was 92.2% (standard error 0.4 points) for the items that a world draws, and 92.1% (2.4 points) where the spread had been at its floor. For the items labelled `weak` it did not rise.",
              "too steep on average, by about a tenth on the log scale, and the draws of the worlds do not mend that. It is one hard simulated case and says nothing about M5."]
    at = [study.index(p) for p in points]
    assert at == sorted(at) and all(word in study for word in ("not measured", "H2", "H4b", "50% threshold"))
    assert "The clustered standard errors take the spread between the items of a department as known too." in text.split("### 6.1")[1].split("### 6.2")[0]  # beside their counts
    trace = (ROOT / "docs" / "review_responses" / "T2.4a-trace.md").read_text()
    paragraph = trace.split("**T2.4's report and the paper's limitations have to say:** \"")[1].split("\" The report gives")[0]
    assert paragraph in text and paragraph.startswith("The fit leaves out runs of days") and paragraph.endswith("trained policies.")
    assert "| recovery-nb | elasticity | +0.038 | +0.007 |" in text and "| recovery-zinb | zero share | -0.016 | +0.002 |" in text
    assert "does not prove that no solution lies above it" in text and "of the items whose price moved on a fitted day, 18 of 18" in text
    page = (ROOT / "docs" / "review_responses" / "T2.4-expected.md").read_text()
    sentence, sizes = page.split("point 6, word for word: \"")[1].split("\" Section 6")[0], text.split("## 7.")[1].split("## 8.")[0]
    assert sentence.startswith("Runs of days without a sale") and sentence.endswith("the sizes of both fits.") and sentence in sizes
    assert "till missing" not in sizes and "In these sets slow sellers get sizes that are too large" in sizes and text.count("too large") == 2
    assert "env_spec 1.3.1 and protocol v1.5.8" in text and "No value of the 48 rows changed" in text


def test_what_the_simulated_sets_say_about_the_sizes(home):
    """Section 8's example."""
    for t in (home.records["trust"]["by_units_a_day"]["zero-inflated"]["suspect days kept"], home.records["trust"]["sets"]["erratic"]["by_units_a_day"]["suspect days kept"]):
        t["1 to 2"]["plain"]["standard_error"], t["4 or more"] = None, {"item_stores": 0}
    text = home.write()[0]
    sizes = text.split("**How far a size can be trusted.**")[1].split("## 8.")[0]
    for row in ("| 0 to 0.5 | 40 | +0.200 ± 0.050 | 0.30 | +0.200 ± 0.050 | 0.30 | +0.200 ± 0.050 | 0.30 |", "| 1 to 2 | 40 | +0.020 ± 0.050 | 0.30 | +0.020 ± 0.050 | 0.30 | +0.020 (one item) | 0.30 |",
                "| 4 or more | 40 | +0.000 ± 0.050 | 0.30 | +0.000 ± 0.050 | 0.30 | none | none |",
                "| recovery-nb: negative binomial, no stockout | 0 | 200 | 2 |", "| recovery-zinb: extra zeros and stockouts | 586 | 200 | 4 |", "| full-size: extra zeros and stockouts, at M5's size | 1000 | 200 | 19 |",
                "| 0 to 0.5 | 40 | +0.300 ± 0.050 | +0.010 ± 0.050 | 40 | +0.300 ± 0.050 | -0.300 ± 0.050 |", "| 1 to 2 | 40 | +0.020 ± 0.050 | +0.020 (one item) | 40 | +0.020 ± 0.050 | +0.020 ± 0.050 |",
                "| 4 or more | 40 | +0.000 ± 0.050 | none | 40 | +0.000 ± 0.050 | +0.000 ± 0.050 |"):
        assert row in sizes, row
    for sentence in ("None of these sets has many sizes of 0.5 or below", "Without a stockout, 150 of the 200 item-stores have a true plain size of 0.5 or less. The fit that drops suspect days finds 120, the one that keeps them 148.",
                     "With 560 stockouts, 150 of the 200 item-stores have a true plain size of 0.5 or less. The fit that drops suspect days finds 130, the one that keeps them 190.", "No parameter is set by any of these simulated sets."):
        assert sentence in sizes, sentence
    assert all(run in text.split("## 12.")[1].split("## 13.")[0] for run in (FULL, "R-20261228-120000-000008", "R-20261228-120000-000009"))


# ---------------------------------------------------------------- section 9 of the page, added after the read
def part(text, head, end):
    return text.split(head)[1].split(end)[0]


def of_both_fits(kept=(8, 19, 2, 21), beta=(-0.004, -0.3, -0.2), flagged=0.217):
    """Section 9's constructed fit. kept: `data`, inelastic edge, elastic edge and wrong sign with the suspect days kept."""
    f = fitted(of(11, 0, 33, 2, 4), days={**BASE["days"], "suspect": {"items": 50, "share": flagged}})
    f["source_counts"]["keeps_suspect_days"] = fit.count_sources(CLASSES, of(kept[0], 0, *kept[1:]))
    for d, x in zip(f["departments"], beta, strict=True):
        d["beta_d"], d["reference_effect"]["primary"]["beta_d"], d["reference_effect"]["keeps_suspect_days"]["beta_d"] = -1.5, -1.5, x
    return f


MOVES = "The number of `data` SKUs hardly moves, but that is no sign of stability: the number with the wrong sign goes from 4 to 21, and the price response of the departments in the table goes from clearly negative to weak or none."
STRONGER = "Under both, most SKUs respond to price more strongly in the simulator than the sales say"
PARTS = "Added after the read: in this fit it is the other way round. With these days dropped the fitted price response is much stronger than with them kept (6.1)."
SHOWN = " Added after the review: that is said of the departments shown there."


DEPENDS = ("The counts depend on how suspected stockout days are treated, which we fixed before we saw the sales. With them dropped, 11 SKUs count as `data`, 33 lie at the inelastic edge, 2 at the elastic edge and 4 have the wrong sign. "
           "With them kept it is 8, 19, 2 and 21.")
LEANS = ("For 33 of these SKUs the estimate was less price-sensitive than the assumed margin band allows, and for 4 it had the wrong sign. The simulator sets them all at the least price-sensitive edge of the band, so they respond to price more strongly than their estimates say. "
         "This raises the value of active pricing, and can favour the arms that price most. For 2 SKUs the estimate was more price-sensitive than the band allows. They are set at its most price-sensitive edge, so they respond less strongly than their estimates say.")


def test_what_is_added_after_the_read(home):
    text = home.write(fit=of_both_fits())[0]
    summary, four, five, sources, seven = part(text, "## 1.", "## 2."), part(text, "## 4.", "## 5."), part(text, "## 5.", "## 6."), part(text, "### 6.1", "### 6.2"), part(text, "## 7.", "## 8.")
    assert 'except what is marked "Added after the read" or "Added after the review"' in text.split("## 1.")[0]
    assert "Added after the read: with the suspect days kept, 8 SKUs instead of 11 would be `data`, and 21 estimates instead of 4 would lie above zero (6.1)." in summary
    assert "Added after the read: 21.7% of the listed days are flagged (section 5)." in summary
    h, dev = BASE["holdout_checks"], next(w for w in BASE["windows"] if w["split"] == "dev")
    assert f"Added after the read: these figures are for the {h['days']:,} of the {300 * (dev['last_day'] - dev['first_day'] + 1):,} days of these item-stores that the rules for suspected stockouts and for prices leave in." in four
    assert "Added after the read: this fit flags 21.7% of the listed days as suspected stockouts. The seven simulated sets without many gaps had 1.0% to 13.0%. The errors measured on them may be too small for this fit." in five and PARTS in five
    fixed, after = sources.split("the paper's pricing findings rest on that assumption.")
    assert "Added" not in fixed.split("\n> ")[1] and fixed.count("Added") == 2 and "Added after the review: protocol 13.1 asks" in fixed and "Added after the read: both treatments of suspected stockout days" in after
    for row in ("| dropped (the fit that counts) | 11 | 0 | 33 | 2 | 4 | 39 | -1.50 | -1.50 | -1.50 |", "| of these, with an `s_i` of 0.5 or less | - | - | 20 | not shown | not shown | 24 | - | - | - |", "| kept | 8 | 0 | 19 | 2 | 21 | 42 | 0.00 | -0.30 | -0.20 |"):
        assert row in after, row
    for sentence in (f"\n> {DEPENDS} {MOVES} We cannot say which treatment is right. {STRONGER}, and by more if the suspected days were true days without demand.\n", "Most of the 11 `data` SKUs are `data` in both fits.", "\n> " + LEANS + "\n",
                     "Added after the review: written on 29 December 2026. A simulated response that is stronger than the sales say has no known net lean: at the same book margin, a price response that is too strong makes price cuts worth more than they are and price rises worth less. Which of the two is larger is not known, so no direction follows for H1 or H2 (D-0580). The elasticity-down levels of the transfer study are the check on how much the response matters, but with the days kept the departments in the table lie beyond its outermost level, a third of the edge value."):
        assert sentence in after, sentence
    assert "Added after the read, but needed whatever the figures are: for the 39 SKUs at a band edge the difference between the two fits is carried nowhere" in part(text, "### 6.4", "### 6.5")
    assert "calibrated only" not in text and "Added after the read: " not in seven and "needed whatever" not in seven  # the trigger does not fire here


@pytest.mark.parametrize("change,gone,stays", [
    ({"kept": (8, 27, 2, 13)}, [MOVES, PARTS], [STRONGER]), ({"beta": (-0.004, -0.6, -0.2)}, [MOVES, PARTS], [STRONGER]), ({"kept": (17, 10, 2, 21)}, [MOVES, PARTS], [STRONGER]),
    ({"flagged": 0.13}, ["may be too small for this fit"], [MOVES]), ({"beta": (-0.004, -0.8, -0.2)}, ["beyond its outermost level", MOVES], ["check on how much the response matters.\n"]),
    ({"kept": (20, 5, 25, 0)}, [STRONGER, "no direction follows for H1 or H2"], []), ({"kept": (13, 33, 0, 4)}, [MOVES, "and by more if"], [STRONGER + ".\n"])], ids=["few more wrong signs", "one department still answers", "the data SKUs move", "no more days than a simulated set", "not beyond the levels", "not in both", "as many with the days kept"])
def test_a_sentence_stands_only_where_it_is_true(home, change, gone, stays):
    text = home.write(fit=of_both_fits(**change))[0]
    assert all(s in text for s in [*stays, "We cannot say which treatment is right."]) and not any(s in text for s in gone)


def test_the_two_sets_with_gaps(home):
    five = part(home.write(fit=of_both_fits())[0], "## 5.", "## 6.")
    for sentence in ("Added after the read (D-0477), with all that follows in this section, and made after it. In the other simulated sets the stockouts, where there are any, begin on random days.", "every series has 21 gaps, or as many as it has room for, in which nothing is sold. Each is twice as long as the shortest run that the rule flags there.", "In the second set, gaps-low-price, a gap began at a low price wherever there was room for one, which was 74.8% of them. The rest fell at random. So the set shows less of the effect than gaps that all begin at low prices would.",
                     "how wrong each fit is if the runs are gaps. They cannot say that those of the recorded sales are.", "The fits of the two sets have the same 50 SKUs."):
        assert sentence in five, sentence
    for row in ("| gaps-random | 22.4% | 0.0% | 11.4% | 5.7% | 40.0% |", "| gaps-low-price | 22.5% | 10.0% | 74.8% | 37.4% | 40.0% |", "| recovery-zinb | 3.0% | 30.0% | - | - | - |",
                "| gaps-low-price | dropped | +1.100 ± 0.050 | 0.30 | -1.100 ± 0.050 | 0.30 | 0 | 0.550 | +1.110 ± 0.050 | 0.30 | +1.120 ± 0.050 | 0.30 |",
                "| gaps-low-price | kept | +1.200 ± 0.050 | 0.30 | -1.200 ± 0.050 | 0.30 | 1 | 0.600 | +1.210 ± 0.050 | 0.30 | +1.220 ± 0.050 | 0.30 |",
                "| gaps-low-price | FOODS_1 | -3.00 | -1.10 | -1.20 | -3.00 | -2.20 | -2.40 |", "| recovery-nb | FOODS_1 | -3.00 | -2.10 | -2.20 | none | -4.20 | -4.40 |",
                "| gaps-low-price | the truth | 30 | 0 | 15 | 5 | 0 |", "| gaps-low-price | kept | 49 | 0 | 0 | 0 | 1 |"):
        assert row in five, row
    assert "one percentage point" not in five and "more than half of the listed days" not in five


def test_the_warnings_beside_the_two_sets_with_gaps(home):
    record = home.records["trust"]
    record["sets"]["gaps-low-price"]["share_of_listed_days_flagged"] = 0.235
    record["sets"]["gaps-low-price"]["gaps"]["share_of_series_with_more_than_half_of_the_days_in_gaps"] = 0.06
    errors = {how: {"fitted_minus_true": an_error(0.7, 48), "log_of_fitted_over_true": an_error(0, 0)} for how in ("suspect days dropped", "suspect days kept")}
    record["skus_in_both_sets_with_gaps"] = {"skus": 48, "elasticity_over_these": {name: errors for name in ("gaps-random", "gaps-low-price")}}
    five = part(home.write()[0], "## 5.", "## 6.")
    assert "The flagged shares of the two sets lie more than one percentage point apart." in five and "In gaps-low-price gaps fill more than half of the listed days in 6.0% of the series." in five
    assert "The fits of the two sets have 48 SKUs in common. The errors of the elasticities over these:" in five and "| gaps-random | dropped | +0.700 ± 0.050 | 0.30 | none | none |" in five


def test_a_closed_department_has_no_price_response(home, few):
    home.records["fit"] = json.loads((few.out / "result.json").read_text())
    text = home.write()[0]
    small, said = [d["dept"] for d in home.records["fit"]["departments"] if "says" in d], part(text, "### 6.1", "### 6.2")
    assert SHOWN not in text  # there is no such sentence to narrow
    assert small and not any(d in said for d in small) and "the departments' elasticities `beta_d`, without a department of one to four items:\n" in said


def test_what_is_added_on_the_prices_that_the_data_hold(home):
    departments = copy.deepcopy(BASE["departments"])
    for d, lasting, other in zip(departments, (0.128, 0.134, 0.1), (0.03, 0.028, 0.02), strict=True):
        d["share_off_reference"] = {"lasting": {"share": lasting}, "other": {"share": other}}
    low = {**BASE["deep_discounts"], "0.50 to 0.70": {"items": 8, "median_lift": 1.07, "largest_lift": 1.94, "the_largest": {"items": 1}}}
    text = home.write(fit=fitted(departments=departments, deep_discounts=low))[0]
    lasting = "Added after the read: most days off the reference price come from lasting changes. So the price response is read mainly from these and not from promotions."
    lift = "Added after the read: at 0.50 to 0.70 of the reference price 8 items had 28 such days or more, and their median lift was 1.07, which is almost none. So few items at such prices are no proof."
    assert lasting in part(text, "### 6.5", "### 6.6") and lift in part(text, "### 6.6", "## 7.")
    departments[1]["share_off_reference"]["lasting"]["share"], low["0.50 to 0.70"]["median_lift"] = 0.02, 1.25
    text = home.write(fit=fitted(departments=departments, deep_discounts=low))[0]
    assert lasting not in text and "which is almost none" not in text


def test_what_is_added_on_the_second_worlds(home):
    both = "these worlds change how much slow items sell and how erratically, both at once, and not how demand answers prices. A change in a difference between arms cannot be put down to dispersion alone."
    fast = "Added after the read: their sizes and levels are not swapped, so that comparison leaves out most of the money for which the two fits differ."
    text = section_7(home, price=1.01)[0]
    before, after = text.split("Added after the read, but asked for before it (D-0445, point 8): the standard errors above, and all that follows in this section.")
    assert "How far a size can be trusted" in before and "So two more sets" in after
    assert "Added after the read, but needed whatever the figures are: " + both in text and fast in text
    text = section_7(home)[0]
    assert both not in text and fast not in text  # it does not fire, so there are no such worlds


def test_weak_estimates_are_listed_but_for_the_elasticities_of_single_items(home):
    fits = copy.deepcopy(BASE["fits"])
    fits["primary"]["FOODS_1"]["standard_error_above_5"] = {"of_the_department": ["event Lent"], "of_items": {"log_k": 2}}
    fits["unpooled"]["FOODS_2"]["standard_error_above_5"] = {"of_the_department": [], "of_items": {"elasticity": 1}}
    fits["unpooled"]["FOODS_3"]["standard_error_above_5"] = {"of_the_department": [], "of_items": {"elasticity": 3, "log_k": 1}}
    text = home.write(fit=fitted(fits=fits))[0]
    said = next(line for line in text.splitlines() if line.startswith("**Estimates with a standard error above 5,**"))
    assert "the fit that counts, FOODS_1: event Lent, 2 of the items' log_k; each item on its own, FOODS_3: 1 of the items' log_k." in said and "elasticity" not in said and "FOODS_2" not in said and "Added after the read" in said


@pytest.mark.parametrize("behind,says", [(0.0011, "No other specification lies within 0.001 nats of its score, the highest."),
                                         (0.0009, "2 specifications lie within 0.001 nats of the highest score, -1.50000, and the rule takes the one of them with the fewest parameters.")])
def test_how_many_specifications_lie_within_the_margin(home, behind, says):
    rows = copy.deepcopy(BASE["candidates"])
    for k, row in enumerate(rows):
        row["score"] = {0: -1.5, 1: -1.5 - behind}.get(k, -3.0)
    assert says in home.write(fit=fitted(candidates=rows, selected={k: v for k, v in fit.select(rows).items() if k in ("spec", "score", "parameters")}))[0]


def test_the_table_of_parameters_is_the_files(home):
    text = home.write()[0]
    table, n = text.split("## 13.")[1], [sum(x["label"] == label for x in OPERATING["parameters"]) for label in ("DATA", "CITED", "ASSUMPTION")]
    assert n == [14, 1, 33] and "Of these 48 parameters 14 are fitted here, 1 is cited from the literature, and 33 are assumptions with a range." in text
    rows = [line for line in table.splitlines() if line.startswith("| P")]
    assert len(rows) == 48 and [r.split(" | ")[0][2:] for r in rows] == sorted(x["id"] for x in OPERATING["parameters"])
    for x in OPERATING["parameters"]:
        row = next(r for r in rows if r.startswith(f"| {x['id']} |"))
        assert f"| {x['label']}" in row and (x["label"] == "DATA" or x["spec_default"] in row and x["spec_range"] in row)
    assert "broekmeulen2019quantifying" in next(r for r in rows if r.startswith("| P38 |"))


def test_where_a_small_department_hides_how_many_prices_moved_another_figure_stands_there(home, few):
    home.records["fit"] = json.loads((few.out / "result.json").read_text())
    text, _ = home.write()
    assert "of the items whose price moved on a fitted day, not shown of 5" in text
    assert "Items over all departments whose price never left its reference on a fitted day, so that they have no estimate of their own: 0." in text


def test_figures_that_people_look_at_first_are_in_no_report(home):
    f = fitted(days={**BASE["days"], "items_with_an_unscored_holdout_day": 98765}, inputs={**BASE["inputs"], "prices_not_in_whole_cents": 87654})
    text, record = home.write(fit=f)
    assert not any(x in text + json.dumps(record) for x in ("98765", "87654", "unscored", "whole_cents"))


# ---------------------------------------------------------------- section 12 of the page, after prof-stats' review
DAYS_APART = {"1": 0.12, "7": 0.07, "28": 0.04}


def reviewed(lags=DAYS_APART, days=40500, price=0.001, **both):
    """Section 9's constructed fit with section 12's held-out days: 300 item-stores, a window of 180 days that ends on day 1,553."""
    f = of_both_fits(**both)
    f["holdout_checks"] |= {"days": days, "residual_autocorrelation": lags}
    f["days"]["outside_span"] = {"items": 17, "share": price} if price is not None else {"items": 3, "says": fit.TOO_FEW}
    return f


def test_the_head_tells_the_two_marks_apart(home):
    head = home.write()[0].split("## 1.")[0]
    assert '"Added after the review" marks what came after prof-stats had reviewed the second version' in head and "with every figure known" in head


def test_the_coverage_is_that_of_the_scored_days(home):
    text = home.write(fit=reviewed())[0]
    summary, four, cover = part(text, "## 1.", "## 2."), part(text, "## 4.", "## 5."), BASE["holdout_checks"]["coverage_by_pit"]
    assert (f"Added after the review: its 50% and 80% intervals held {100 * cover['0.5']:.1f}% and {100 * cover['0.8']:.1f}% of the scored days, which are 75.0% of the held-out days. "
            "The others were left out, at least about 94% of them as suspected stockouts, that is, because nothing was sold on them for many days in a row (section 4).") in summary
    assert "of the held-out days (section 4)" not in summary
    assert ("Added after the review: the other 13,500 were left out as suspected stockouts, which the rule picks by their own zero sales (section 5), or because of their price. The open record does not say how many by which. "
            "Over all days of the fit prices set aside at most about 700, so at least about 94% of the 13,500 are suspected stockouts. "
            "So these figures say nothing about how well the model predicts long runs without a sale. And if such runs were genuine, even a right model would not give the last column on the days that remain.") in four


def test_a_closed_share_bounds_nothing(home):
    """The number of days set aside for their price is closed with one to four items behind it."""
    text = home.write(fit=reviewed(price=None))[0]
    assert "The open record does not say how many by which. So these figures say nothing" in part(text, "## 4.", "## 5.")
    assert "which are 75.0% of the held-out days. The others were left out as suspected stockouts, that is, because nothing was sold on them for many days in a row, or because of their price (section 4)." in part(text, "## 1.", "## 2.")


def test_the_holdout_has_no_standard_error_and_says_why(home):
    assert ("Added after the review: these figures have no standard error. One clustered by item needs sums by item, which the fit did not keep. They rest on 50 items at 6 stores in one window of 180 days, "
            "and the residuals of its days are correlated, so the number of days overstates how much was seen. The same window chose this specification among the 24 (section 3), so it is no independent test of it.") in part(home.write(fit=reviewed())[0], "## 4.", "## 5.")
    assert "in one window of 180 days, so the number of days overstates how much was seen." in home.write(fit=reviewed(lags={**DAYS_APART, "7": -0.01}))[0]


def sentence(sources, precise=(0, 0, 0), on_dept=0, data_on_dept=0, lags=DAYS_APART):
    """The two paragraphs that the paper gets under env_spec 5.2's threshold, without the fourth sentence. sources: `data`, `weak`, and the three outside the band."""
    f = fitted(of(*sources), data_on_dept)
    f["holdout_checks"]["residual_autocorrelation"] = lags
    return program.paper_says({"fit": f, "counts": counted(precise, both=0, on_dept=on_dept, sizes=sources[2:], data=sources[0])})


REST = "For {} of the 39 altogether the standard error is more than half the size of the estimate. That limit is relative: an estimate near zero can miss it although its whole interval lies outside our band. "
OVER = "{} of these were precise all the same. There the sales gave an answer, and we replace it by the edge of our assumed band. "
CAVEAT = ("The precision goes by the standard error that the fit states. That one treats days as independent, and the residuals of this fit are not, so it is probably too small{}. On simulated sales with few price changes it was too small as well, "
          "a little for estimates that rest on the SKU's own prices and clearly for those that rest on its department{} (6.3). A small standard error also does not make an estimate right: prices were not set by an experiment, and the estimates depend on how suspected stockout days are treated.")
ALSO, NONE = ", also for the 11 SKUs whose elasticity comes from the data", "; none of the 11 and none of the 20 precise ones at the inelastic edge do"
EDGE = "39 estimates fell outside the band or had the wrong sign, and are set at its edge. "


@pytest.mark.parametrize("case,says", [
    (((11, 0, 33, 2, 4), (20, 1, 3)), EDGE + OVER.format(24) + REST.format(15) + CAVEAT.format(ALSO, NONE)),
    (((11, 2, 31, 2, 4), (20, 1, 3)), EDGE.replace("39", "37") + OVER.format(24) + "2 estimates lay inside the band but were not precise, and are set at the estimate. " + REST.format(15) + CAVEAT.format(ALSO, NONE)),
    (((11, 39, 0, 0, 0),), "39 estimates lay inside the band but were not precise, and are set at the estimate. " + REST.format(39) + CAVEAT.format(ALSO, "; none of the 11 do")),
    (((11, 0, 39, 0, 0),), EDGE + REST.format(39) + CAVEAT.format(ALSO, "; none of the 11 do")),
    (((11, 0, 39, 0, 0), (39, 0, 0)), EDGE + OVER.format(39) + CAVEAT.format(ALSO, NONE.replace("20", "39"))),
    (((11, 0, 31, 2, 6), (20, 1, 3)), EDGE + OVER.format("At least 23") + CAVEAT.format(ALSO, NONE)),
    (((11, 0, 37, 0, 2), (0, 0, 1)), EDGE + CAVEAT.format(ALSO, "; none of the 11 do")),
    (((11, 35, 0, 0, 4), (0, 0, 2)), "4 estimates fell outside the band or had the wrong sign, and are set at its edge. Some of these may be precise all the same, and we would then replace an answer of the sales by the edge of our assumed band. "
     "35 estimates lay inside the band but were not precise, and are set at the estimate. " + CAVEAT.format(ALSO, "; none of the 11 do")),
    (((11, 0, 33, 2, 4), (20, 1, 3), 5), EDGE + OVER.format(24) + REST.format(15) + CAVEAT.format(ALSO, "; none of the 11 and 5 of the 20 precise ones at the inelastic edge do")),
    (((11, 0, 33, 2, 4), (20, 1, 3), 5, 7), EDGE + OVER.format(24) + REST.format(15) + CAVEAT.format(ALSO, "; 7 of the 11 and 5 of the 20 precise ones at the inelastic edge do")),
    (((11, 0, 33, 0, 6), (4, 0, 3), 1), EDGE + OVER.format(7) + REST.format(32) + CAVEAT.format(ALSO, "; none of the 11 do")),
    (((11, 0, 4, 30, 5), (2, 10, 3), 1), EDGE + CAVEAT.format(ALSO, "; none of the 11 do")),
], ids=["the first fit's sources", "two weak", "none outside the band", "none precise", "all precise", "the number over all is closed", "closed, and none in the open sources", "one to four outside", "some rest on their department",
        "data SKUs too", "few precise at the inelastic edge", "few at the inelastic edge"])
def test_the_second_sentence(case, says):
    if case[0] == (11, 0, 4, 30, 5):
        says = EDGE + OVER.format("At least 13") + CAVEAT.format(ALSO, "; none of the 11 do")
    assert sentence(*case)[0].split(" Of the 11 SKUs whose elasticity counts as calibrated")[0] == f"For 39 {SECOND}" + says


@pytest.mark.parametrize("sources,on_dept,ends", [((4, 0, 40, 2, 4), 5, ", also for the 4 SKUs whose elasticity comes from the data|; 5 of the 20 precise ones at the inelastic edge do"),
                                                  ((4, 40, 3, 0, 3), 0, ", also for the 4 SKUs whose elasticity comes from the data|"), ((0, 0, 40, 5, 5), 0, "|; none of the 20 precise ones at the inelastic edge do")], ids=["few data SKUs", "few of both", "no data SKU"])
def test_the_second_sentence_with_few_data_skus(sources, on_dept, ends):
    precise = (20, 1, 3) if sources[2] > 20 else (2, 0, 1)
    assert CAVEAT.format(*ends.split("|")) in sentence(sources, precise, on_dept)[0]


def test_the_words_on_the_residuals_stand_only_where_they_go_together():
    text = sentence((11, 0, 33, 2, 4), (20, 1, 3), lags={**DAYS_APART, "28": -0.01})[0]
    assert "The precision goes by the standard error that the fit states. On simulated sales with few price changes it was too small, a little for" in text and "treats days as independent" not in text


@pytest.mark.parametrize("sources,says", [((11, 0, 33, 2, 4), LEANS), ((11, 0, 35, 0, 4), LEANS.split(" For 2 SKUs")[0].replace("33", "35")), ((11, 0, 0, 39, 0), "For 39 SKUs the estimate was more" + LEANS.split("2 SKUs the estimate was more")[1]), ((11, 39, 0, 0, 0), None)],
                         ids=["both ways", "none at the elastic edge", "at the elastic edge only", "none outside the band"])
def test_which_way_the_assumption_leans(sources, says):
    assert sentence(sources)[1:] == ([says] if says else [])


def test_the_first_sentence_has_no_words_on_the_lean(home):
    """5.2 puts them, and the words on both treatments, under the second. The report gives the table and the words under the first too, but not as the paper's."""
    f = fitted(of(30, 4, 9, 5, 2))
    six = part(home.write(fit=f, counts=counted((5, 4, 1), on_dept=2, sizes=(9, 5, 2), data=30))[0], "### 6.1", "### 6.2")
    assert six.count("\n> ") == 1 and "The paper says, in the words that env_spec 5.2 fixed:\n\n> " + FIRST in six and "\n\nAdded after the read: The counts depend on how suspected stockout days are treated" in six
    assert "least price-sensitive edge" not in six and "asks for a decision" not in six and "Added after the review: 9 of these" not in six


def test_what_stands_around_the_second_sentence(home):
    text = home.write(fit=reviewed())[0]
    six = part(text, "### 6.1", "### 6.2")
    assert ("Added after the review: env_spec 5.2 has other words for this case since its version 1.8.0 (D-0479, D-0492, D-0510). They were fixed after the read, with the counts of the first fit known, and before any arm had a score. "
            "The first of them replace a sentence that was fixed before the read, which blamed the precision of the data for every SKU that is not `data`, also where the assumed band overrides a precise estimate. The paper says, here and under the table:\n\n> For 39 " + SECOND) in six
    assert six.index("\n> For 39 ") < six.index("\n> For 33 of these") < six.index("| Suspect days |") < six.index("\n> The counts depend") < six.index("`data` in both fits.")
    assert not any(x in text for x in ("waits for Hari's signature", "that sentence does not hold", "asks for a decision if another fit"))
    assert "For the other 39 it is an assumption (6.1). Added after the review: 24 of these have an estimate that is precise enough, but it lies outside the assumed margin band, which overrides it (6.1). Added after the read: " in part(text, "## 1.", "## 2.")
    assert "which overrides it" not in home.write(fit=reviewed(), counts=counted((0, 0, 0)))[0]


@pytest.mark.parametrize("change,names", [({"lags": {**DAYS_APART, "28": -0.01}}, "that the residuals are not independent"), ({"kept": (8, 27, 2, 13)}, "that the number of `data` SKUs hardly moves while the wrong signs and the price response do"),
                                          ({"kept": (13, 33, 0, 4)}, "that the number of `data` SKUs hardly moves while the wrong signs and the price response do and that more SKUs do so with the days kept"),
                                          ({"kept": (20, 5, 25, 0)}, "that the number of `data` SKUs hardly moves while the wrong signs and the price response do and that most SKUs respond more strongly in the simulator under both treatments")])
def test_words_that_do_not_hold_for_this_fit_are_named(home, change, names):
    assert f"Added after the review: env_spec 5.2 wrote these words for the first fit, and asks for a decision if another fit takes its place. Left out here, because it does not hold: {names}.\n" in home.write(fit=reviewed(**change))[0]


def test_two_open_departments_beside_a_small_one_are_the_larger_ones(home):
    f = reviewed()
    f["departments"][1] = {"dept": "FOODS_2", "items": 4, "says": fit.TOO_FEW}
    assert MOVES.replace("departments in the table", "two larger departments") in home.write(fit=f)[0]


def test_the_words_are_those_of_env_spec(home):
    """Each stretch of 5.2's second sentence, of the lean and of the words under the table, between its numbers."""
    spec = " ".join((ROOT / "docs" / "env_spec.md").read_text().split("- Above it: ")[1].split("- **No count inside a small group**")[0].split())
    f = reviewed()
    f["source_counts"]["primary"] |= {"weak": 2, "edge_inelastic": 31}
    f["departments"][1] = {"dept": "FOODS_2", "items": 4, "says": fit.TOO_FEW}
    six = part(home.write(fit=f, counts=counted(sizes=(31, 2, 4)))[0], "### 6.1", "### 6.2")
    texts = [re.search(start + r'.*?"', spec).group()[1:-1] for start in ('"For <n_rest> of the 50 SKUs', '"For <n_low> of these', '"For <n_high> SKUs the', '"The counts depend')]
    stretches = [x.strip(" ;(),.") for text in texts for x in re.split(r"<\w+>", text)]
    assert len(stretches) == 29 and all(x in six for x in stretches), [x for x in stretches if x not in six]


def test_where_the_number_over_all_is_closed(home):
    """6 with the wrong sign and 2 at the elastic edge: the sum would give the 2."""
    f = reviewed()
    f["source_counts"]["primary"] |= {"edge_inelastic": 31, "wrong_sign": 6}
    text = home.write(fit=f, counts=counted((20, 1, 3), sizes=(31, 2, 6)))[0]
    assert "| of these, with an `s_i` of 0.5 or less | - | - | 20 | not shown | 3 | not shown | - | - | - |" in text and "A number that is not shown belongs to one to four SKUs, or would tell something of them (D-0329)." in text
    assert "Added after the review: at least 23 of these have an estimate that is precise enough" in text


@pytest.mark.parametrize("both,data,says", [(6, 11, "Most of the 11 `data` SKUs are"), (5, 11, "At most half of the 11 `data` SKUs are"), (3, 4, None), (0, 0, None)])
def test_how_many_are_data_in_both_fits_is_said_in_words(home, both, data, says):
    f = of_both_fits()
    f["source_counts"]["primary"]["data"] = data
    text = home.write(fit=f, counts=counted(both=both, data=data))[0]
    assert says + " `data` in both fits." in text if says else "in both fits." not in part(text, "### 6.1", "### 6.2")


CLOSED = "Added after the review: how many of the precise ones at the inelastic edge rest on their department (6.2) is not given, because that group or its source has one to four SKUs (D-0329).\n"


@pytest.mark.parametrize("counts,closed", [({}, False), ({"on_dept": 5}, False), ({"precise": (3, 1, 3), "on_dept": 1}, True), ({"precise": (0, 1, 3)}, False)], ids=["none", "some", "closed", "none precise"])
def test_the_caveat_on_the_precise_estimates_can_be_applied(home, counts, closed):
    """Which of the precise ones rest on their department stands in the sentence, and both figures of the study in 6.3."""
    text = home.write(fit=reviewed(), counts=counted(**counts))[0]
    own = home.records["study"]["estimated"]["own"]["log"]
    assert (own["coverage95"], own["rms_z"]) == pytest.approx((0.922, 1.24), abs=0.005) and (CLOSED in text) == closed
    assert ("Added after the review: for the items whose estimate rests on their own prices it was 92.2% (standard error 0.4 points, 549 departments) and 1.24. The 92.2% of point 4 is another quantity. "
            "Of the 11 SKUs that a world draws in this fit 11 rest on their own prices (6.2).") in part(text, "### 6.3", "### 6.4")


def beside_a_small_group(text):
    """What the page gives beside a number of SKUs or items of one to four, in a sentence or in a row of a table."""
    found, heads = re.findall(r"[^.|]*\b(?:\d+|[Nn]one|[Aa]ll|[Mm]ost|half) of (?:the |these |them |their )?[1-4]\b(?![\d.,%]).*", text), None
    for line in text.splitlines():
        cells = [x.strip() for x in line.strip("|").split("|")]
        if not line.startswith("|"):
            heads = None
        elif heads is None:
            heads, sized = cells, [k for k, x in enumerate(cells) if x in ("SKUs", "Items", "Number")]
        elif any(cells[k] in ("1", "2", "3", "4") for k in sized) and any(re.fullmatch(r"[-+]?\d[\d.,]*%?", x) for k, x in enumerate(cells) if k not in sized):
            found.append(line)
    return found


@pytest.mark.parametrize("change", [{}, {"counts": {"on_dept": 5}}, {"counts": {"precise": (3, 1, 3), "on_dept": 1}}, {"sources": (11, 0, 31, 2, 6)}, {"sources": (4, 0, 40, 2, 4)}, {"sources": (46, 0, 2, 1, 1)}, {"sources": (30, 13, 3, 2, 2)}, {"sources": (2, 1, 40, 3, 4)}],
                         ids=["as it is", "some rest on their department", "few precise ones", "one small source", "few data SKUs", "few others", "few at the inelastic edge", "few of all but one"])
def test_no_group_of_one_to_four_skus_has_a_count_beside_its_size(home, change):
    sources = change.get("sources", (11, 0, 33, 2, 4))
    counts = counted(**({"sizes": sources[2:], "data": sources[0], "precise": tuple(x - x // 2 for x in sources[2:]), "both": sources[0] // 2 + 1} | change.get("counts", {})))
    f = fitted(of(*sources))
    text, record = home.write(fit=f, counts=counts, **checked(f, corners=(0, 0, sources[0])))  # a check that did not fire
    assert beside_a_small_group(text) == [] and not small_group(counts) and not small_group(record)


@pytest.mark.parametrize("line", ["and 1 of the 2 at the elastic edge.", "None of the 3 rests on it.", "| Source | SKUs | Precise |\n|---|---|---|\n| `edge_elastic` | 2 | 1 |"])
def test_that_look_finds_what_it_looks_for(line):
    assert beside_a_small_group(line)


LEFT_OUT = ("Added after the review: protocol 13.1 asks for the SKUs of every source by shelf-life class. That split is left out, because a source of one to four SKUs may give its number of SKUs only and the other rows would tell the rest (D-0500). "
            "It gets a row in the deviations table (T7.1a). The two rows that env_spec 5.2 asks for")


def test_the_sources_are_not_split_by_class(home):
    six = part(home.write(fit=reviewed())[0], "### 6.1", "### 6.2")
    assert "| Source | What it means | SKUs |\n" in six and "the same in every world | 33 |\n" in six and LEFT_OUT + " stand by class, `data` (P11) and all other SKUs together (P27):\n" in six
    assert "| SKUs | Number | Short life | Medium life | Not perishable |\n|---|---|---|---|---|\n| `data` | 11 | 5 | 2 | 4 |\n| all others | 39 | 10 | 13 | 16 |\n" in six
    assert "| perishable | 30 | 76.7% |" in six and "| not perishable | 20 | 80.0% |" in six


@pytest.mark.parametrize("sources,given", [(of(4, 0, 40, 2, 4), False), (of(46, 0, 0, 0, 4), False), (["data"] * 13 + ["edge_elastic"] * 2 + ["edge_inelastic"] * 35, True), (["data"] * 14 + ["edge_elastic"] * 2 + ["edge_inelastic"] * 34, False)],
                         ids=["few data SKUs", "few others", "as many others as the small source has", "fewer"])
def test_when_the_two_rows_by_class_stand(home, sources, given):
    six = part(home.write(fit=fitted(sources))[0], "### 6.1", "### 6.2")
    assert ("| all others |" in six) == ("| perishable | 30 |" in six) == (LEFT_OUT + " stand by class" in six) == given and "| all | 50 |" in six
    assert (LEFT_OUT + ", `data` (P11) and all other SKUs together (P27), are not given by class either, and nor are the rows by class of the test below. One of the two has fewer than five SKUs, or they would tell something of the classes of a source of one to four." in six) != given


def test_no_class_of_a_small_source_can_be_worked_out():
    """Three classes of five SKUs and four sources, in every way. Whoever reads the sizes of the sources and the two rows by class, or that these
    are not given, can rule out no number of SKUs of a source of one to four in any class."""
    names = ("data", "edge_inelastic", "edge_elastic", "wrong_sign")
    one_class = [{**dict(zip(names, x, strict=True)), "weak": 0, "items": 5} for x in itertools.product(range(6), repeat=4) if sum(x) == 5]
    left, given = defaultdict(set), 0
    for classes in itertools.product(one_class, repeat=3):
        sizes = {s: sum(x[s] for x in classes) for s in names}
        rows = program.split_by_class({**sizes, "weak": 0, "by_class": dict(zip(program.CLASSES, classes, strict=True))})
        given += rows is not None
        for s in names:
            if sizes[s] in range(1, 5):
                for k, x in enumerate(classes):
                    left[sizes[s], s, k, *sizes.values(), rows and tuple(rows)].add(x[s])
    assert given and all(found == set(range(key[0] + 1)) for key, found in left.items())


def test_the_number_above_zero_is_given_over_all_classes(home):
    f = fitted(of(30, 4, 9, 5, 2))
    nine = part(home.write(fit=f, **checked(f))[0], "## 9.", "## 10.")
    assert "| SKUs | Number | p10 | p25 | median | p75 | p90 |\n" in nine and "| all | 50 |" in nine and "Shelf life" not in nine and "Short life" not in nine


DEPENDENT = ("In this fit they are not. The residuals of held-out days have correlations of +0.120, +0.070 and +0.040 at 1, 7 and 28 days (section 4). So `s_i` is probably too small for this reason too, by how much was not measured. "
             "The study above cannot show it, because its simulated sets draw every day by itself. So does the set full-size, where the same check gives -0.018, -0.006 and -0.011. The standard errors clustered by item and price week (6.1) can show only the part within a week.")
TOUCHES = "The dependence touches the 11 SKUs that a world draws, since 1.96 `s_i` sets 11 of their 11 upper widths (6.4), and the numbers of precise estimates in 6.1."
LIMITS = ("Limits of the point: 7 and 28 days are whole weeks, so part of it may be weekday patterns of single items, which the model has by department only. The correlations are of days after those of the fit, so part may be drift that a forecast misses. "
          "And no label of a drawn SKU hangs on it. Their largest upper end is 1.25, so none has an `s_i` above about 0.11, and it could more than double before a `data` SKU became `weak`.")
SPREAD = "Added after the review: the residuals of days that lie 1, 7 and 28 days apart go together. The simulator draws each day by itself (env_spec 17, L6), so sales over several days should vary more in the recorded store than in the simulated one."


def test_the_dependence_between_days(home):
    f = reviewed()
    for d in f["departments"]:
        d["share_off_reference"] = {"lasting": {"share": 0.13}, "other": {"share": 0.03}}
    text = home.write(fit=f)[0]
    said = part(text, "### 6.3", "### 6.4")
    assert "Added after the review: the standard errors take the days as independent (env_spec 5.3, item 7). " + DEPENDENT in said and SPREAD in part(text, "## 4.", "## 5.")
    assert "Where a price stays for weeks this costs most, and most days off the reference price come from lasting changes (6.5). " + TOUCHES in said and LIMITS in said
    f = reviewed()
    f["envelope"]["elasticity"]["up"]["max"] = 1.7  # an s_i of up to 0.27, and twice that is above 0.5
    text = home.write(fit=f)[0]
    assert "Where a price stays for weeks" not in text and TOUCHES in text and "no label of a drawn SKU hangs on it" not in text


def test_without_dependence_only_the_assumption_is_named(home):
    text = home.write(fit=reviewed(lags={**DAYS_APART, "28": -0.01}))[0]
    assert "the standard errors take the days as independent (env_spec 5.3, item 7).\n" in text and "In this fit they are not." not in text and SPREAD not in text


def test_the_price_response_is_that_of_the_departments_shown(home):
    f = reviewed()
    assert PARTS in home.write(fit=f)[0] and SHOWN not in home.write(fit=f)[0]
    f["departments"][1] = {"dept": "FOODS_2", "items": 4, "says": fit.TOO_FEW}
    assert PARTS + SHOWN in home.write(fit=f)[0]


def test_the_rule_for_suspect_runs(home):
    five = part(home.write(fit=reviewed())[0], "## 5.", "## 6.")
    beside = part(five, "in the direction of H1 and H2 if those are the trained policies.", "The size of these errors")
    assert ("Added after the review: the rule behind these words. A run of listed days without a sale is left out if it is at least max(7, ceil(ln(100) / m)) days long, where m is the item-store's mean daily sales (env_spec 5.3, item 2).") in beside
    for sentence in ("A Poisson seller with that mean on every day would begin so long a run on a given day with a probability of at most 1%. So \"too long to be chance\", here and in section 7, says too much.",
                     "The rule flags too many runs, for two reasons that env_spec names. Demand more erratic than Poisson has longer runs. And the 1% holds for each starting day, so over the hundreds of days of a series the chance of at least one such run is much higher.",
                     "On simulated sets without a stockout every flagged day is genuine: 1.0% to 2.0% of the listed days in three of them, and 12.0% in the one with very erratic demand.",
                     "Added after the review: how many of these runs the fitted model itself would make by chance has not been looked at. Such a description was agreed (event 4339, point 3) and is postponed (event 4494). It would set nothing."):
        assert sentence in beside, sentence


def test_the_very_erratic_sets_stand_beside_the_recoveries(home):
    five = part(home.write(fit=reviewed())[0], "## 5.", "## 6.")
    for row in ("| erratic | elasticity | +6.100 | +6.200 |", "| erratic | log of expected demand | +6.120 | +6.220 |", "| erratic-stockouts | elasticity | +7.100 | +7.200 |", "| erratic | 12.0% | 60.0% | - | - | - |",
                "| erratic | dropped | +6.100 ± 0.050 | 0.30 | -6.100 ± 0.050 | 0.30 | 0 | 3.050 | +6.110 ± 0.050 | 0.30 | +6.120 ± 0.050 | 0.30 |", "| erratic-stockouts | FOODS_1 | -3.00 | -7.10 | -7.20 | none | -14.20 | -14.40 |",
                "| erratic-stockouts | kept | 43 | 0 | 0 | 0 | 7 |"):
        assert row in five, row
    assert ("Added after the review: the two sets of very erratic sellers (section 7) stand here and in the tables below. The first two versions of this report left them out, though the figures were on file. In the set erratic every flagged run is genuine, "
            "and the mean error of the elasticity is +6.100 in the fit that the worlds take and +6.200 in the other.") in five


def test_what_else_was_too_wide(home):
    """Section 12: figures whose basis is narrower than the sentence beside them."""
    f = reviewed()
    for d in f["departments"]:
        d["share_off_reference"] = {"lasting": {"share": 0.13}, "other": {"share": 0.03}}
    text = home.write(fit=f)[0]
    n = BASE["items"]
    assert ("Added after the review: these are items with a price record in every week of days 84 to 1,941 at every store but the one in reserve, and with a sale on at least 10% of the train windows' days at the stores of the fit. They are ranked by sales and split into five groups of equal size, "
            f"and a hash takes ten of each. Only {n['listed_throughout']:,} of the {n['foods']:,} pass the first condition, so the {n['chosen']} are long-lived products. That condition reads the price records of the test windows, but no sale in them.") in part(text, "## 2.", "## 3.")
    assert "33 are assumptions with a range. Section 13 lists them. Added after the review: one of the 14 is the elasticity (P11), and it is fitted for 11 of the 50 SKUs only. The other 39 take an assumption (6.1)." in part(text, "## 2.", "## 3.")
    assert "Added after the review: only the scored days of section 4 count in it, so long runs without a sale had no say in the choice." in part(text, "## 3.", "## 4.")
    assert "Added after the review: that counts days. How much each kind of change weighs in the fit hangs on how far the prices moved too, which is not given by kind." in part(text, "### 6.5", "### 6.6")
    assert "Added after the review: days left out as suspected stockouts do not count in a lift. If they were genuine, the lifts would be lower." in part(text, "### 6.6", "## 7.")
    assert f"Added after the review: {BASE['loadings_floored_at_0']} of the 50 loadings came out below 0 and were set to 0. A loading is the correlation of an item's estimate with its department's (env_spec 5.2)." in part(text, "### 6.2", "### 6.3")
    f["departments"][0]["share_off_reference"]["other"]["share"] = 0.2
    assert "that counts days" not in home.write(fit=f)[0]  # nor the sentence that it corrects


def test_the_small_sizes_are_given_for_both_fits(home):
    text, _, _ = section_7(home)
    assert ("About 50% to 75% of the item-stores have a plain size of 2 or less" in text and
            "read the worlds themselves. Added after the review: these two shares are of the fit that drops suspect days, which the worlds take. With the days kept they are about 75% to 90% and about 25% to 50%." in text)
    assert "real stockouts are the likelier reason. Added after the review: that is an argument from chance, for days that are independent, made before the read. It is no measurement." in text


@pytest.mark.parametrize("kept,said", [((-0.35, -0.38), True), ((-0.35, 0.01), False)])
def test_the_sizes_where_many_runs_are_gaps(home, kept, said):
    for name, x in zip(("gaps-random", "gaps-low-price"), kept, strict=True):
        home.records["trust"]["sets"][name]["price"]["suspect days kept"]["plain_size"]["mean_error"] = x
    text = part(home.write(fit=reviewed())[0], "## 7.", "## 8.")
    assert (("Added after the review: in these seven sets the rule flags 1.0% to 13.0% of the listed days, and in this fit 21.7%. In the two sets with many gaps (section 5) the mean error of the log of the plain size is -0.350 and -0.380 with the suspect days kept, "
             "and +0.110 and +1.110 with them dropped. So the small errors with the days kept, in the tables above, do not carry over to a store where many of the runs are gaps.") in text) is said
    assert ("do not carry over" in text) is said


def test_the_leading_scores(home):
    rows = copy.deepcopy(BASE["candidates"])
    for k, row in enumerate(rows):
        row["score"] = {0: -1.5, 1: -1.5009}.get(k, -3.0)
    chosen = {k: v for k, v in fit.select(rows).items() if k in ("spec", "score", "parameters")}
    says = "Added after the review: the scores of these 2 differ by at most 0.00090, so they say little about which of them is right."
    assert says in part(home.write(fit=fitted(candidates=rows, selected=chosen))[0], "## 3.", "## 4.")
    rows[1]["score"] = -1.6
    assert "say little about which" not in home.write(fit=fitted(candidates=rows, selected=chosen))[0]
