"""The fixed texts that stand beside a result. The answers are in section 9 of docs/review_responses/T3.7f-expected.md, worked out by hand before this file and
before the code. Every input here is constructed."""
import numpy as np
import pytest
from arms import data
from campaigns import checked, one_shift_level, whole

from analysis import confirm as A

SENS = {name: {"mde": 0.1, "power": 0.5, "n": 8} for name in ("C2.1", "C2.2", "llm-A")}
GAP = "A larger gap between the naive rule and the reference planner makes every difference in score smaller"
NEVER = " Neither a stronger reference planner nor a weaker naive rule is conservative everywhere."
SMALLER = f"{GAP}, and so makes it easier to establish that a difference is smaller than 0.05.{NEVER}"
OF_H4 = (f"{GAP}. That makes it harder for the lead without shift to reach 0.05, and easier for the lead at the outermost level to fall below it.{NEVER}")


@pytest.mark.parametrize("lead, equivalent", [(0.02, True), (0.10, False)])
def test_what_a_larger_gap_makes_easier_stands_beside_practical_equivalence(lead, equivalent):
    """5.4: once in each text, right after the first sentence that it is about."""
    arms = [A.compare(data([0.5 + lead] * 12, [0.5] * 12, b=b), 0.0125) for b in ("heuristic", "pto")]
    for abstract in (False, True):
        said = A.h2_sentences(*arms, SENS, abstract=abstract)
        at = [i for i, s in enumerate(said) if "was established to be smaller than 0.05" in s]
        assert len(at) == (2 if equivalent else 0) and said.count(SMALLER) == bool(at)
        assert not at or said[at[0] + 1] == SMALLER


def test_it_stands_beside_the_equivalence_of_a_model_too():
    s = A.compare(data([0.52] * 12, [0.5] * 12, b="llm-A"), 0.025)
    models = {"llm-A": {"name": "model-a-1", "date": "2026-12-01"}}
    for abstract in (False, True):
        said = A.h1_sentences({"llm-A": s}, models, SENS, {}, True, abstract)
        assert said.count(SMALLER) == 1 and "smaller than 0.05, the smallest" in said[said.index(SMALLER) - 1]


def test_the_abstract_is_one_text(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "TEST_WORLDS", 2)
    monkeypatch.setattr(A, "TEST_SEEDS", 4)
    level = {"naive": 100.0, "oracle": 200.0, "hindsight": 240.0, "ppo": 152.0}
    res = A.results(checked(whole(tmp_path, profit=lambda arm, i, k=0: level.get(arm, 150.0)), ("H2", "H1")), ("H2", "H1"), SENS)
    found = [(x["place"], x["where"]) for x in res.sentences if x["text"] == SMALLER]
    assert found == [("H2", "results"), ("H2", "abstract"), ("H1", "results")]


def test_a_claim_of_equivalence_that_is_taken_back_does_not_bring_it():
    ppo = np.full((12, 10), 0.52)
    ppo[0] = [0.02, *[5.18 / 9] * 9]  # its lowest NS, on a pair that keeps its difference
    s = A.compare(data(ppo, [0.5] * 12, crashed=[("ppo", (at, 0, slice(None))) for at in (9, 10, 11)]), 0.0125)
    assert not s.main.equivalent and s.main.below.first and s.main.above.first
    said = A.after(s)
    assert any("so we do not claim it" in x for x in said) and SMALLER not in said


def test_what_a_larger_gap_does_to_h4_ends_its_summary(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "TEST_WORLDS", 2)
    monkeypatch.setattr(A, "TEST_SEEDS", 4)
    c = checked(whole(tmp_path, one_shift_level()), ("H4",))
    res = A.results(c, ("H4",), SENS)
    for where in ("results", "abstract"):
        said = [x["text"] for x in res.sentences if x["place"] == "H4 heuristic summary" and x["where"] == where]
        assert said[-1] == OF_H4 and said.count(OF_H4) == 1
    assert not any(GAP in x["text"] for x in res.sentences if x["place"].startswith("H4 pto"))
