"""The parameter-file loader (env_spec 1.3.1 section 0 and section 16 item 15; D-0036, D-0093, D-0130),
tested against the format of configs/params/operating_t25.json (T2.5, passed by prof-or r2).

Section 0 says "the simulator refuses to load a parameter file in which" its listed rules fail, so the
loader is storegym's (T2.3), not the world generator's. Interface (D-0140):
  storegym.params.load(path) -> dict keyed by parameter ID; ValueError naming the ID that breaks a rule
  storegym.params.assign_params(rows) -> dict in storegym.assign.DEFAULTS' shape
  storegym.params.elasticity_source(beta_tilde, s, band) -> one of section 5.2's five sources
Each refusal test starts from a copy of the real file whose pending DATA rows are filled in, changes
one thing, and expects that one thing to be named.

Registration is not the loader's (D-0145). The loader checks format only: a DATA row needs a
non-empty registered_data_file and field. Whether that file is registered with the harness, and
unchanged since, is checked by the registered parameter-file check, scripts/check_param_file.py,
which calibration-analyst extends in T2.4 when DATA rows first get files. So the fixture's
"data/derived/FIXTURE.parquet" is a format placeholder, not a registered file, and these tests do not
ask the loader to look it up. The per-SKU rules (a SKU without a source, a source
that disagrees with 5.2) wait for T2.4's per-SKU format; 5.2's rule itself is tested now."""
import json
from pathlib import Path

import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

FILE = Path(__file__).resolve().parents[2] / "configs" / "params" / "operating_t25.json"
# Section 15's 48 IDs: P01-P08, P10-P22, P25-P28, P30-P47, P50-P54
ALL_IDS = ({f"P{i:02d}" for i in range(1, 9)} | {f"P{i}" for i in range(10, 23)} | {f"P{i}" for i in range(25, 29)}
           | {f"P{i}" for i in range(30, 48)} | {f"P{i}" for i in range(50, 55)})
SOURCES = {"data", "weak", "edge_inelastic", "edge_elastic", "wrong_sign"}


def _params():
    return K.sg().params


def _today():
    return json.loads(FILE.read_text())


def _complete():
    """The real file with every pending DATA row given a data file and a field (a fixture, not data)."""
    d = _today()
    for r in d["parameters"]:
        if r["label"] == "DATA":
            r["source"]["registered_data_file"] = r["source"]["registered_data_file"] or "data/derived/FIXTURE.parquet"
            r["source"]["field"] = r["source"]["field"] or "FIXTURE"
    return d


def _row(d, pid):
    return next(r for r in d["parameters"] if r["id"] == pid)


def _load(tmp_path, d):
    path = tmp_path / "params.json"
    path.write_text(json.dumps(d))
    return _params().load(path)


def _refused(tmp_path, d, name):
    with pytest.raises(ValueError, match=name):
        _load(tmp_path, d)


def test_the_file_lists_section_15s_48_parameters():
    ids = [r["id"] for r in _today()["parameters"]]
    assert len(ids) == 48 and set(ids) == ALL_IDS


def test_todays_file_is_refused_while_a_data_row_is_pending(tmp_path):
    """Section 0: a DATA parameter with no registered data file and field. Today all 14 wait for
    T2.4, so the file T2.5 filed is refused; once T2.4 fills them, this test expects it to load."""
    d = _today()
    pending = [r["id"] for r in d["parameters"] if r["label"] == "DATA"
               and not (r["source"].get("registered_data_file") and r["source"].get("field"))]
    if pending:
        with pytest.raises(ValueError, match="|".join(pending)):
            _params().load(FILE)
    else:
        assert set(_params().load(FILE)) >= ALL_IDS


def test_a_complete_file_loads(tmp_path):
    loaded = _load(tmp_path, _complete())
    assert set(loaded) >= ALL_IDS
    assert {pid: loaded[pid]["label"] for pid in ALL_IDS} == {r["id"]: r["label"] for r in _today()["parameters"]}


@pytest.mark.parametrize("pid", ["P10", "P01", "P30", "P38", "P50"])
def test_a_parameter_without_a_label_is_refused(tmp_path, pid):
    """Section 0: "a parameter has no label". A label outside DATA, CITED, ASSUMPTION is no label, and
    a section 15 parameter missing from the file has none either (D-0140)."""
    d = _complete()
    del _row(d, pid)["label"]
    _refused(tmp_path, d, pid)
    d = _complete()
    _row(d, pid)["label"] = "ESTIMATE"
    _refused(tmp_path, d, pid)
    d = _complete()
    d["parameters"] = [r for r in d["parameters"] if r["id"] != pid]
    _refused(tmp_path, d, pid)


@pytest.mark.parametrize("missing", ["registered_data_file", "field"])
def test_a_data_parameter_needs_its_data_file_and_field(tmp_path, missing):
    d = _complete()
    _row(d, "P17")["source"][missing] = None
    _refused(tmp_path, d, "P17")


@pytest.mark.parametrize("pid,keys", [("P31", ["range", "spec_range"]), ("P01", ["spec_range"]),
                                      ("P50", ["spec_range"])])
def test_an_assumption_needs_a_range(tmp_path, pid, keys):
    """Section 0: "an ASSUMPTION has no range". 15.3 rows carry range and spec_range; 15.2 and 15.4
    rows carry spec_range (for P50-P54 it points to protocol 8.1)."""
    d = _complete()
    for k in keys:
        _row(d, pid).pop(k, None)
    _refused(tmp_path, d, pid)


def test_a_cited_value_keeping_our_range_needs_that_range_marked_assumed(tmp_path):
    """Section 0 (D-0130): a CITED parameter may keep a range we chose; the file records it as an
    assumption with the decision that set it. P38 as filed does so and loads (test above). Without
    that record, or with it labelled otherwise or without its decision, a generated table would print
    the range as sourced, so the file is refused."""
    for change in (lambda r: r.pop("range_basis"),
                   lambda r: r["range_basis"].update(label="CITED"),
                   lambda r: r["range_basis"].pop("decision")):
        d = _complete()
        change(_row(d, "P38"))
        _refused(tmp_path, d, "P38")


def test_a_cited_value_without_a_range_loads_and_one_without_a_source_does_not(tmp_path):
    """Section 0: CITED needs a verified ref; a range is optional for it (D-0130)."""
    d = _complete()
    for k in ("range", "spec_range", "range_basis"):
        _row(d, "P38").pop(k, None)
    assert "P38" in _load(tmp_path, d)
    d = _complete()
    _row(d, "P38")["cited"] = []
    _refused(tmp_path, d, "P38")


def test_p30_must_equal_the_recorded_classification_band(tmp_path):
    """5.2 step 0, item 15: P30 differs from the band recorded before T2.4 read any M5 sales, unless
    the file cites the deviation decision that changed it (key `deviation_decision` in the file's
    classification_band record; D-0140, since the file has no such key today)."""
    d = _complete()
    _row(d, "P30")["default"]["perishable"] = [0.25, 0.50]
    _refused(tmp_path, d, "P30")
    d["classification_band"]["deviation_decision"] = "D-9999"
    assert "P30" in _load(tmp_path, d)
    d = _complete()
    d["classification_band"]["non_perishable"] = [0.15, 0.40]
    _refused(tmp_path, d, "P30")


def test_assign_defaults_equal_the_files_defaults(tmp_path):
    """The build plan's request (D5): storegym.assign.DEFAULTS and the file cannot drift."""
    rows = _load(tmp_path, _complete())
    assert K.sg().assign.DEFAULTS == _params().assign_params(rows)


# ----------------------------------------------------------------- section 5.2 step 2's source rule
PERISHABLE, NON_PERISHABLE = (0.25, 0.45), (0.15, 0.35)  # the G1-default band, the file's record


@pytest.mark.parametrize("band,beta,s,source", [
    (PERISHABLE, -3.0, 0.2, "data"),
    (PERISHABLE, -3.0, 0.5, "data"),            # s_i <= 0.5
    (PERISHABLE, -4.0, 0.2, "data"),            # |beta| = 1/g_lo is inside
    (PERISHABLE, -2.2223, 0.2, "data"),         # just inside 1/g_hi = 2.2222...
    (PERISHABLE, -3.0, 0.51, "weak"),
    (PERISHABLE, -2.2221, 0.2, "edge_inelastic"),
    (PERISHABLE, -0.01, 3.0, "edge_inelastic"),  # near-zero estimates included
    (PERISHABLE, -4.01, 0.2, "edge_elastic"),
    (PERISHABLE, -9.0, 2.0, "edge_elastic"),
    (PERISHABLE, 0.0, 0.1, "wrong_sign"),
    (PERISHABLE, 0.7, 0.1, "wrong_sign"),
    (PERISHABLE, 5.0, 0.1, "wrong_sign"),       # positive beyond 1/g_lo: wrong sign (reading)
    (NON_PERISHABLE, -3.0, 0.2, "data"),
    (NON_PERISHABLE, -2.5, 0.2, "edge_inelastic"),
    (NON_PERISHABLE, -6.6, 0.9, "weak"),
    (NON_PERISHABLE, -7.0, 0.2, "edge_elastic"),
])
def test_elasticity_source_follows_section_5_2(band, beta, s, source):
    assert _params().elasticity_source(beta, s, band) == source


@given(st.floats(-20, 20), st.floats(0, 5), st.sampled_from([PERISHABLE, NON_PERISHABLE]))
def test_every_estimate_gets_exactly_the_source_5_2_gives(beta, s, band):
    g_lo, g_hi = band
    if beta >= 0:
        want = "wrong_sign"
    elif -beta < 1 / g_hi:
        want = "edge_inelastic"
    elif -beta > 1 / g_lo:
        want = "edge_elastic"
    else:
        want = "data" if s <= 0.5 else "weak"
    got = _params().elasticity_source(beta, s, band)
    assert got in SOURCES and got == want, (beta, s, band, got)
