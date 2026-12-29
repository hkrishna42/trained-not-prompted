"""A raise of the cap that comes after a test score (protocol 9.6, with 7.1, 7.5, 7.8, 13.2 and 13.4). The answers are in section 15 of
docs/review_responses/T3.7f-expected.md, worked out by hand before this file and before the code. Every campaign is constructed."""
import constructed as C
import pytest
from arms import data
from campaigns import checked, tier2, whole

from analysis import confirm as A
from analysis import describe
from analysis import records as R

W1, W2 = C.WORLDS
FAMILIES = ("H2", "H1")
SENS = {"C2.1": {"mde": 0.1, "power": 0.5, "n": 8}, "C2.2": {"mde": 0.1, "power": 0.5, "n": 8}, "llm-A": {"mde": None, "power": None, "n": 6}}
ON_8 = SENS | {"llm-A": {"mde": 0.1, "power": None, "n": 8}}
ON_0 = SENS | {"llm-A": {"mde": None, "power": None, "n": 0}}
SECOND = ("In a secondary comparison on the pairs that were played, model-a-1 closed more of the gap than these policies (0.086, 95% interval 0.045 to 0.100; secondary, "
          "unadjusted, one of N secondary intervals).")
UNTESTED = ("There is no confirmatory result against model-a-1: by the plan's cost rule, six pairs no longer fitted into the budget as it stood before it was raised with test "
            "results known, after what had been spent by then on the arms that this budget had kept ({}).")
KEPT = ("model-a-1 stayed in this comparison only because the budget was raised with test results known ({}). That can only make H1 harder to support. A finding that model-a-1 "
        "is ahead of these policies was made possible by that decision, and should be read with that in mind.")
TWICE = "its episodes twice lost days to technical failures"


@pytest.fixture(autouse=True)
def eight_pairs(monkeypatch):
    monkeypatch.setattr(A, "TEST_WORLDS", 2)
    monkeypatch.setattr(A, "TEST_SEEDS", 4)


def of(ns):
    """Profits with ppo at NS 0.60 on every pair and the model at ns, by the pair's place."""
    def profit(arm, i, k=0):
        return 160.0 if arm == "ppo" else 100 + 100 * ns(i) if arm == "llm-A" else C.profit(arm, i, k)
    return profit


def nearly(i):
    return 0.59 if i == 0 else 0.70


def raised(lab, pairs=6, **more):
    d = lab.decision("The cap is raised; 8 pairs are played.")
    step = lab.decision("The second use of the cost rule, with the cap before the raise: " + (f"P_LLM at {pairs} pairs." if pairs else "cut 7, stop."))
    lab.config["late_raise"] = {"raise": d, "step": step, "pairs": pairs, "worlds": [W1, W2], "kept": [], "h3": []} | more
    return d, step


def result(lab, families=FAMILIES, sens=SENS):
    c = checked(lab, families)
    return A.results(c, families, sens), c


def h1(res, where):
    return [x["text"] for x in res.sentences if x["place"] == "H1" and x["where"] == where]


def secondary(res):
    return [x["text"] for x in res.sentences if "secondary comparison" in x["text"]]


def test_the_test_is_made_on_the_steps_pairs_and_the_abstract_names_what_all_pairs_show(tmp_path):
    lab = C.base(tmp_path, profit=of(nearly))
    raised(lab)
    res, c = result(lab)
    s = res.studies["C1 llm-A"]
    assert (s.main.n, s.main.lead, s.data.pairs) == (6, "neither", [(w, k) for w in (W1, W2) for k in (0, 1, 2)])
    for where in ("results", "abstract"):
        said = h1(res, where)
        assert said.count(SECOND) == 1 and said[0].startswith("Against model-a-1, the difference was not distinguished; with six pairs")
    row, = A.tables_of(res, c)["late_raise"]
    assert (row["pairs_played"], row["pairs_tested"]) == (8, 6)


def test_without_the_raise_the_same_records_put_the_model_ahead(tmp_path):
    res, _ = result(C.base(tmp_path, profit=of(nearly)), sens=ON_8)
    assert res.studies["C1 llm-A"].main.lead == "behind" and secondary(res) == []


def test_all_pairs_stand_beside_a_test_that_supports_h1(tmp_path):
    lab = C.base(tmp_path, profit=of(lambda i: 0.50))
    raised(lab)
    res, c = result(lab)
    assert res.verdicts["H1"] == "supported" and secondary(res) == []
    describe.add(res, A.fallback(A.of_closed_blocks(c)))
    tested, both = (next(r for r in res.tables["second_list"] if r["list"] == name) for name in ("C1 llm-A", "C1 llm-A, all pairs (9.6)"))
    assert [(r["pairs"], r["difference"]) for r in (tested, both)] == [(6, "0.100"), (8, "0.100")]
    assert both["in_N"] == tested["in_N"] + 1  # the tested one's 95% interval is H1's own


@pytest.mark.parametrize("ns, more", [(nearly, [SECOND]), (lambda i: 0.50, [])], ids=["the model's side", "the policies' side"])
def test_cut_7(tmp_path, ns, more):
    lab = C.base(tmp_path, profit=of(ns))
    _, step = raised(lab, 0)
    res, c = result(lab, sens=ON_0)
    describe.add(res, A.fallback(A.of_closed_blocks(c)))
    tables = A.tables_of(res, c)
    assert tables["detectable_h1"] == [] and [r["result"] for r in tables["confirmatory"] if r["family"] == "H1"] == [res.verdicts["H1"], "no result"]
    assert [r["pairs"] for r in tables["second_list"] if r["list"].startswith("C1 llm-A")] == [0, 8]
    assert h1(res, "abstract") == h1(res, "results") == [UNTESTED.format(step), *more]
    assert res.verdicts["H1"].startswith("not supported: not tested") and res.title == {"tuning": False, "prompting": False}


def test_a_model_that_only_the_raise_kept(tmp_path):
    lab = C.base(tmp_path, profit=of(lambda i: 0.50))
    d, _ = raised(lab, kept=["llm-A"])
    res, _ = result(lab)
    assert h1(res, "results").count(KEPT.format(d)) == 1 and KEPT.format(d) not in h1(res, "abstract")


def test_a_model_that_is_ahead_on_the_tested_pairs_is_named_once(tmp_path):
    lab = C.base(tmp_path, profit=of(lambda i: 0.70))
    raised(lab)
    res, _ = result(lab)
    assert res.studies["C1 llm-A"].main.lead == "behind" and secondary(res) == []


@pytest.mark.parametrize("left, untested, expected", [
    (True, None, f"There is no confirmatory result against model-a-1, because {TWICE}."), (True, "D-0009", UNTESTED.format("D-0009")),
    (False, None, f"There is no result against model-a-1, because {TWICE}."), (False, "D-0009", f"There is no result against model-a-1, because {TWICE}.")])
def test_a_model_without_a_tested_pair(left, untested, expected):
    """left: whether its two untested pairs are there."""
    tested = A.compare(data([0.6] * 6, [0.5] * 6, b="llm-A", lost=[("llm-A", (slice(None), 0, 0))]), 0.025)
    both = A.compare(data([0.6] * 8, [0.5] * 8, b="llm-A", lost=[("llm-A", (slice(None, 6 if left else 8), 0, 0))]), A.POINTS)
    models = {"llm-A": {"name": "model-a-1", "date": "2027-02-01"}}
    assert A.h1_sentences({"llm-A": tested}, models, SENS, {"llm-A": [TWICE]}, True, True, wide={"llm-A": both}, untested=untested) == [expected]


def test_the_list_of_h3_is_that_of_the_old_cap(tmp_path):
    lab = whole(tmp_path, tier2())
    raised(lab, 8, h3=["C3.2"])
    lab.config["h3"] = ["C3.1"]
    res, c = result(lab, ("H2", "H1", "H3"), ON_8)
    assert res.studies["C3.1"].alpha == 0.025 and "C3.2" not in res.studies and "C3.2" not in res.verdicts["H3"]
    describe.add(res, A.fallback(A.of_closed_blocks(c)))
    row, = (r for r in res.tables["second_list"] if r["list"].startswith("C3.2"))
    assert row["pairs"] == 8 and row["in_N"] == 3
    lab.config["late_raise"]["h3"] = []
    with pytest.raises(R.Refused, match="h3 differs"):
        result(lab, ("H3",))


def test_h3_is_descriptive_on_six_tested_pairs(tmp_path):
    lab = whole(tmp_path, tier2())
    raised(lab)
    lab.config["h3"] = ["C3.1", "C3.2"]
    res, _ = result(lab, ("H3",))
    assert res.verdicts["H3"] == "descriptive: with 6 pairs planned, its tests could not reject (section 1)"


@pytest.mark.parametrize("change, words", [
    ({"pairs": 4}, "4 pairs"), ({"pairs": 0}, "cut 7"), ({"pairs": 10}, "more than"), ({"worlds": [W1]}, "its worlds"), ({"kept": ["llm-B"]}, "llm-B"),
    ({"step": "D-0999"}, "not a decision")])
def test_what_the_decisions_do_not_bear_out_is_refused(tmp_path, change, words):
    lab = C.base(tmp_path)
    raised(lab)
    lab.config["late_raise"] |= change
    with pytest.raises(R.Refused, match=words):
        result(lab)


def test_the_number_that_is_played_stands_in_one_of_the_decisions(tmp_path):
    lab = C.base(tmp_path)
    raised(lab, **{"raise": lab.decision("The cap is raised.")})
    with pytest.raises(R.Refused, match="8 pairs"):
        result(lab)


def test_a_smaller_set_of_worlds_is_the_one_on_record(tmp_path):
    lab = C.base(tmp_path)
    raised(lab, 4, worlds=[W2])
    sens = SENS | {"llm-A": {"mde": None, "power": None, "n": 4}}
    lab.config["late_raise"]["subset"] = lab.decision("The subset is another world.")
    with pytest.raises(R.Refused, match="subset"):
        result(lab, sens=sens)
    lab.config["late_raise"]["subset"] = lab.decision(f"The subset is {W2}.")
    assert result(lab, sens=sens)[0].studies["C1 llm-A"].data.pairs == [(W2, k) for k in C.SEEDS]


def test_the_detectable_difference_is_that_of_the_tested_pairs(tmp_path):
    lab = C.base(tmp_path)
    raised(lab)
    with pytest.raises(R.Refused, match="for 8 pairs"):
        result(lab, sens=ON_8)
    res, c = result(lab)
    assert {r["pairs"] for r in A.tables_of(res, c)["detectable_h1"]} == {6}
