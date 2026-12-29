"""A new run that started before the decision on a repair and its review (7.1). The answers are in section 12 of docs/review_responses/T3.7f-expected.md, written
before this file and before the code. Every campaign is constructed."""
import constructed as C
import pytest
from campaigns import checked
from test_records import REPAIRED, runs_of

from analysis import confirm as A
from analysis import records as R

W1 = C.WORLDS[0]
SENS = {name: {"mde": 0.1, "power": 0.5, "n": 8} for name in ("C2.1", "C2.2", "llm-A")}
TOLD = "Some episodes were played again before the decision on the repair and its review were on file, and a score or a profit of theirs had been seen"


@pytest.fixture(autouse=True)
def small(monkeypatch):
    monkeypatch.setattr(A, "TEST_WORLDS", 2)
    monkeypatch.setattr(A, "TEST_SEEDS", 4)


def repaired(root, steps="E D V L", profit=None, close=True):
    """The heuristic's first run is stale. steps: E the early run, D the decision, V its review, L the later run. profit: what E earns on each of its pairs."""
    lab = C.base(root, close=(3,))
    old, runs = runs_of(lab)[0], {}

    def earns(records, skus):
        for r, s in zip(records, skus, strict=True):
            r["profit"], s["profit_by_sku"] = profit, [profit / 2] * 2
    for step in steps.split():
        if step == "D":
            d = lab.decision("A fault in the simulator; the first run is stale (10.6).")
            lab.config["stale"] = {old: d}
        elif step == "V":
            lab.config["reviewed"] = {d: lab.note("The repair is right.", "prof-stats")["seq"]}
        else:
            runs[step] = lab.run("heuristic", freezes=REPAIRED, change=earns if step == "E" and profit else None)["run_id"]
    if close:
        lab.close(1)
    return lab, runs


def early(lab, run, **says):
    lab.config["early"] = {run: {"decision": lab.decision("The run that started too early is set aside (7.1)."), **says}}


def stops(lab):
    return {s["stop"] for s in checked(lab).open}


def h2(lab):
    c = checked(lab)
    res = A.results(c, ("H2",), SENS)
    return res, res.studies["C2.1"], [x["text"] for x in res.sentences if TOLD in x["text"] and x["where"] == "results"]


def test_an_early_run_that_nothing_names(tmp_path):
    assert 1 in stops(repaired(tmp_path)[0])


def test_an_early_run_that_nobody_had_looked_at(tmp_path):
    lab, runs = repaired(tmp_path, profit=200.0)
    early(lab, runs["E"], seen=False)
    c = checked(lab)
    assert c.open == [] and {c.records["heuristic", W1, s, None]["run_id"] for s in C.SEEDS} == {runs["L"]}
    res, s, said = h2(lab)
    assert s.main.lead == "ahead" and s.main.estimate == pytest.approx(0.235) and not s.under and said == []
    beside = [(r["episode"], r["run"], r["seen"], float(r["early_profit"]), float(r["later_profit"])) for r in A.tables_of(res, c)["early_runs"]]
    assert beside == [(f"heuristic/{W1}/{i}/-", runs["E"], False, 200.0, 150.0 - i) for i in C.SEEDS]


@pytest.mark.parametrize("says", [{}, {"seen": "no"}, {"seen": None}])
def test_the_decision_has_to_say_whether_a_score_was_seen(tmp_path, says):
    lab, runs = repaired(tmp_path)
    early(lab, runs["E"], **says)
    with pytest.raises(R.Refused, match="whether"):
        checked(lab)


def test_a_run_that_is_not_early_cannot_be_named_so(tmp_path):
    lab, runs = repaired(tmp_path)
    for run in (runs["L"], next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "pto"), "R-20270101-000000-000000"):
        early(lab, run, seen=False)
        with pytest.raises(R.Refused, match=f"{run}.*early"):
            checked(lab)


@pytest.mark.parametrize("steps, expected", [("D L V", True), ("D V L", False)])
def test_the_review_has_to_be_on_file_too(tmp_path, steps, expected):
    assert (1 in stops(repaired(tmp_path, steps)[0])) is expected


def test_a_repair_whose_review_is_not_named_gives_no_result(tmp_path):
    """The checks print it, and the analysis says what to add."""
    lab, _ = repaired(tmp_path, "D V L")
    assert h2(lab)[1].main.lead == "ahead"
    (d, seq), = lab.config["reviewed"].items()
    lab.config["reviewed"] = {lab.decision("Another repair (10.6)."): seq}  # a review is named, and not this one's
    assert checked(lab).open == [] and R.report(checked(lab), {})["repairs"] == [{"decision": d, "reviewed": "the configuration's `reviewed` does not name its review"}]
    with pytest.raises(R.Refused, match=f"`reviewed` does not name the review of {d}.*Add {d} with the number of the ledger event"):
        h2(lab)


def test_a_review_has_to_be_one(tmp_path):
    lab, _ = repaired(tmp_path, "D L")
    d, = lab.config["stale"].values()
    lab.config["reviewed"] = {d: 1}
    with pytest.raises(R.Refused, match="no review"):
        checked(lab)


def test_what_was_seen_has_to_hold_with_both(tmp_path):
    lab, runs = repaired(tmp_path, profit=200.0)
    early(lab, runs["E"], seen=True)
    res, s, said = h2(lab)
    assert s.main.estimate == pytest.approx(0.235) and s.main.lead == "neither", "the figures are those of the later runs, and the yes needs both"
    assert sorted((round(float(x.main.estimate), 4), x.main.lead) for x in s.under.values()) == [(-0.0225, "neither"), (0.235, "ahead")]
    assert res.verdicts["H2"].startswith("not supported")
    d = lab.config["early"][runs["E"]]["decision"]
    text, = said
    assert text == (f"{TOLD} ({d}). With those runs the result is these policies not distinguished from the tuned heuristic, and with the later ones it is these "
                    "policies ahead of the tuned heuristic. We claim only what holds with both.")  # the classification's name is the one that 10.3's sentence has
    assert [r["notes"] for r in A.tables_of(res, checked(lab))["closing_notes"] if r["comparison"] == "C2.1"] == ["with the early runs", "with the later runs"]
    assert runs["E"] in res.used, "its records enter the result"


def test_one_result_with_both_needs_no_sentence(tmp_path):
    lab, runs = repaired(tmp_path, profit=150.0)
    early(lab, runs["E"], seen=True)
    _, s, said = h2(lab)
    assert s.main.lead == "ahead" and len(s.under) == 2 and said == []


def test_the_early_scores_under_every_closing_note(tmp_path):
    lab, runs = repaired(tmp_path, profit=200.0)
    early(lab, runs["E"], seen=True)
    lab.close(1, after=lab.decision("The list's hash was right; the words were not."), read=True)
    res, s, _ = h2(lab)
    assert sorted(x.main.lead for x in s.under.values()) == ["ahead", "ahead", "neither", "neither"] and s.main.lead == "neither"
    said, = [x["text"] for x in res.sentences if "was corrected" in x["text"] and x["where"] == "results"]
    assert said.count("the runs that had started before the repair was reviewed") == 2 and lab.config["early"][runs["E"]]["decision"] in said
