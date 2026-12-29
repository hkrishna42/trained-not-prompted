"""analysis/slow_tail.py on constructed tables of a count, by hand. No figure here comes from a run.

Two kinds of eight sets, so a quarter has two sets. Own errors by seed 1 to 8, and the seeds whose verdict is "within the limit":
  nb    0.2 -0.3 0.0 -0.1 0.3 -0.2 0.1 -0.4, seeds 2, 4, 8.  In order: 8 2 | 6 4 | 3 7 | 1 5, so 2, 1, 0 and 0 of 2.
  zinb  -0.1 -0.2 ... -0.8, seeds 1 and 8.                   In order: 8 7 | 6 5 | 4 3 | 2 1, so 1, 0, 0 and 1 of 2.
"""
import csv
import json

import pytest

from analysis import slow_tail
from analysis.calibration import fit
from analysis.realism import report
from analysis.realism.sides import Refused

COLUMN = "high_days, volume group 5"
OWN = {"nb": [0.2, -0.3, 0.0, -0.1, 0.3, -0.2, 0.1, -0.4], "zinb": [-s / 10 for s in range(1, 9)]}
PASSED = {"nb": {2, 4, 8}, "zinb": {1, 8}}


def put(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


@pytest.fixture
def run(tmp_path, monkeypatch):
    def go(sets=8, counted=None, after=lambda folder: None):
        folder, out = tmp_path / "R-20260101-000000-abcdef", tmp_path / "out"
        (folder / "tables").mkdir(parents=True)
        out.mkdir()
        sizes, verdicts, rates = [], [], []
        for kind, own in OWN.items():
            for seed, error in list(enumerate(own, 1))[:sets]:
                line = {"kind": kind, "seed": seed, "fault": "tail too light", "times": "the limit", "row": "volume group 5", "right_fitted": error}
                sizes += [line, line | {"times": "twice the limit", "right_fitted": 9}, line | {"row": "volume group 4", "right_fitted": 9}, line | {"fault": "k too small", "right_fitted": 9}]
                said = "within the limit; a difference is there" if seed in PASSED[kind] else "not settled" if seed % 2 else "unlike; a difference is there"
                line = {"kind": kind, "seed": seed, "simulator": "the limit", "values": "fitted", "fault": "tail too light", "high_days, volume group 4": "within the limit", COLUMN: said}
                verdicts += [line] + [line | other | {COLUMN: "within the limit"} for other in ({"values": "true"}, {"simulator": "twice the limit"}, {"simulator": "right", "fault": ""})]
            rates.append({"kind": kind, "simulator": "the limit", "values": "fitted", "fault": "tail too light", "comparison": "high_days", "row": "volume group 5", "sets": sets,
                          "within the limit": (counted or {"nb": 3, "zinb": 2})[kind]})
        for name, rows in (("sizes", sizes), ("verdicts", verdicts), ("rates", rates)):
            put(folder / "tables" / f"{name}.csv", rows)
        (folder / "result.json").write_text(json.dumps({"data_origin": "simulated"}))
        files = {n: {"sha": fit.sha256(folder / n)} for n in ("result.json", *(f"tables/{t}.csv" for t in ("sizes", "verdicts", "rates")))}
        events = [{"type": "run_start", "data": {"run_id": folder.name, "cmd": ["python", "-m", "analysis.realism.rates"]}}, {"type": "run_end", "data": {"run_id": folder.name, "exit": 0, "files": files}}]
        (tmp_path / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
        monkeypatch.setattr(report, "LEDGER", tmp_path / "events.jsonl")
        monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
        after(folder)
        slow_tail.main([str(folder)])
        return out
    return go


def test_the_quarters_by_hand(run):
    out = run()
    record = json.loads((out / "result.json").read_text())
    assert [(q["kind"], q["quarter"], q["sets"], q["within_the_limit"]) for q in record["quarters"]] == [
        ("nb", 1, 2, 2), ("nb", 2, 2, 1), ("nb", 3, 2, 0), ("nb", 4, 2, 0), ("zinb", 1, 2, 1), ("zinb", 2, 2, 0), ("zinb", 3, 2, 0), ("zinb", 4, 2, 1)]
    assert [(q["own_error_from"], q["own_error_to"]) for q in record["quarters"][:4]] == [("-0.400", "-0.300"), ("-0.200", "-0.100"), ("0.000", "0.100"), ("0.200", "0.300")]
    assert record["metrics"] == {"kinds": 2, "sets": 16} and record["data_origin"] == "simulated" and record["count"]["run"] == "R-20260101-000000-abcdef"
    claims = json.loads((out / "claims.json").read_text())
    assert claims == {"nb_quarter_1": "2 of 2", "nb_quarter_2": "1 of 2", "nb_quarter_3": "0 of 2", "nb_quarter_4": "0 of 2",
                      "zinb_quarter_1": "1 of 2", "zinb_quarter_2": "0 of 2", "zinb_quarter_3": "0 of 2", "zinb_quarter_4": "1 of 2"}
    table = list(csv.DictReader((out / "tables" / "exploratory_slow_tail.csv").read_text().splitlines()))
    assert len(table) == 8 and table[0] == {"kind": "nb", "quarter": "1", "sets": "2", "within_the_limit": "2", "own_error_from": "-0.400", "own_error_to": "-0.300"}


def test_quarters_need_sets_that_four_divides(run):
    with pytest.raises(Refused, match="cannot be cut into quarters"):
        run(sets=6, counted={"nb": 2, "zinb": 1})


def test_the_total_has_to_be_the_counts_own(run):
    with pytest.raises(Refused, match="rates.csv"):
        run(counted={"nb": 3, "zinb": 3})


def test_a_table_that_is_not_the_ledgers_is_refused(run):
    with pytest.raises(Refused, match="not the file that the ledger has"):
        run(after=lambda folder: (folder / "tables" / "sizes.csv").write_text("changed\n"))
