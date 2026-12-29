"""Protocol 7.2 to 7.8, 8.4 to 8.6, 13.2 and 13.4 on constructed inputs. Every expected answer is in sections 1 to 6, 9, 10 and 12 of
docs/review_responses/T3.7b-expected.md, written before the code that it tests."""
import re
from pathlib import Path

import numpy as np
import pytest
from arms import NAN, cents, data, simple
from hypothesis import given
from hypothesis import strategies as st

from analysis import confirm as A

DELTA = 0.05


# --------------------------------------------------------------------------------------------- 1. the sign-flip test
@pytest.mark.parametrize("d, up, down", [
    (cents(*range(1, 7)), 1 / 64, 1), (cents(*range(-6, 0)), 1, 1 / 64), ([0.03] * 12, 1 / 4096, 1),
    (cents(*range(1, 17)), 1 / 65536, 1), ([0.1, 0.2, -0.1], 3 / 8, 7 / 8), ([0.0] * 5, 1, 1),
    (cents(*range(1, 121)), 1 / 100_001, 1)])
def test_known_p_values(d, up, down):
    assert A.p_values(d) == (pytest.approx(up, abs=1e-15), pytest.approx(down, abs=1e-15))


def test_the_interquartile_mean_is_the_statistic_of_every_flipped_vector():
    assert A.p_values([1, 2, 3, 4], stat="iqm") == (1 / 8, 1)


@pytest.mark.parametrize("d, below, above, lead, equivalent", [
    ([0.01] * 8, 1 / 256, 1 / 256, "ahead", True), ([0.05] * 8, 1, 1 / 256, "ahead", False),
    ([0.0] * 8, 1 / 256, 1 / 256, "neither", True)])
def test_equivalence(d, below, above, lead, equivalent):
    o = A.compare(simple(d), 0.0125).main
    assert (o.below.p, o.above.p, o.lead, o.equivalent) == (below, above, lead, equivalent)


@pytest.mark.parametrize("n, repeats, bounds", [(12, 4000, (0.01953, 0.00611, 0.03487)), (24, 1000, (0.02655, 0.00944, 0.04475))])
@pytest.mark.parametrize("seed, draw", [(1, lambda g, n: g.normal(size=n)), (2, lambda g, n: g.uniform(-1, 1, n)),
                                        (3, lambda g, n: g.standard_t(2, n))])
def test_symmetric_null_data_reject_no_more_often_than_alpha(n, repeats, bounds, seed, draw):
    g = np.random.default_rng(seed)
    p = np.array([A.p_values(draw(g, n))[0] for _ in range(repeats)])
    for alpha, bound in zip((0.0125, 0.025 / 9, 0.025), bounds, strict=True):
        assert (p <= alpha).mean() <= bound


def test_the_second_seed_decides_nothing_and_flags():
    d = np.random.default_rng(4).normal(0.05, 0.1, 24)
    ends = [A.ends(d, 0.0125, seed)[0] for seed in (A.SEED, A.SECOND)]
    assert ends[0] != ends[1]
    study = A.compare(simple(d - sum(ends) / 2), 0.0125)
    assert (study.main.lead, study.second.lead) == (("ahead", "neither") if ends[0] > ends[1] else ("neither", "ahead"))
    assert study.main.up.p != study.second.up.p
    text = study.flags()
    assert text[0].startswith("This result is Monte Carlo-unstable: a second set of sign vectors gives ")
    calm = A.compare(simple(cents(*range(1, 121))), 0.0125)
    assert calm.second.lead == "ahead" and calm.flags() == []
    assert A.compare(simple(cents(*range(1, 17))), 0.0125).second is None


# ---------------------------------------------------------------------------------------------------- 2. the interval
KEPT = [-0.0207, 0.0190, 0.0201, 0.05, 0.06, 0.07, 0.08, 0.09]


@pytest.mark.parametrize("d, alpha, printed", [
    (cents(*range(1, 7)), 0.025, "0.010 to 0.060"), (cents(*range(1, 7)), 0.0125, "no bound to no bound"),
    (cents(*range(1, 7)), 0.025 / 3, "no bound to no bound"), (cents(*range(1, 6)), 0.025, "no bound to no bound"),
    (cents(*range(1, 8)), 0.0125, "0.010 to 0.070"), (cents(*range(1, 8)), 0.025 / 3, "0.010 to 0.070"),
    (cents(*range(1, 9)), 0.0125, "0.020 to 0.070"), (cents(*range(1, 9)), 0.025 / 9, "no bound to no bound"),
    (cents(*range(1, 10)), 0.025 / 9, "0.010 to 0.090"),
    (KEPT, 0.0125, "-0.0003 to 0.080"), ([round(v + 0.0005, 4) for v in KEPT], 0.0125, "0.0002 to 0.081"),
    ([round(0.05 - v, 4) for v in KEPT], 0.0125, "-0.030 to 0.0503"),
    ([-0.03, 0.01, 0.02, 0.025, 0.028, 0.08, 0.09, 0.10], 0.025, "0.000 to 0.085"),
    ([-0.03, 0.01, 0.0201, 0.025, 0.028, 0.08, 0.09, 0.10], 0.025, "0.00003 to 0.085")])
def test_known_intervals(d, alpha, printed):
    assert A.span(A.ends(d, alpha)) == printed


def test_an_end_that_leaves_delta_out():
    lo, hi = A.ends([round(0.0495 - v, 4) for v in KEPT], 0.0125)
    assert (lo, hi) == (pytest.approx(-0.0305), pytest.approx(0.0498)) and A.num(hi) == "0.0498"


@pytest.mark.parametrize("d, alpha, side, null, p", [
    (KEPT, 0.0125, 0, 0, 4 / 256), ([round(v + 0.0005, 4) for v in KEPT], 0.0125, 0, 0, 3 / 256),
    ([round(0.05 - v, 4) for v in KEPT], 0.0125, 1, DELTA, 4 / 256),
    ([round(0.0495 - v, 4) for v in KEPT], 0.0125, 1, DELTA, 3 / 256),
    ([-0.03, 0.01, 0.02, 0.025, 0.028, 0.08, 0.09, 0.10], 0.025, 0, 0, 7 / 256),
    ([-0.03, 0.01, 0.0201, 0.025, 0.028, 0.08, 0.09, 0.10], 0.025, 0, 0, 6 / 256)])
def test_the_tests_beside_those_intervals(d, alpha, side, null, p):
    assert A.p_values(d, null)[side] == p


@given(st.lists(st.integers(-2000, 2000), min_size=1, max_size=10), st.sampled_from([0.025, 0.0125, 0.025 / 3, 0.025 / 9]))
def test_the_interval_is_an_interval_and_agrees_with_the_tests(tenths, alpha):
    d = np.array(tenths) / 10_000
    grid = np.linspace(d.min() - 0.01, d.max() + 0.01, 21)
    up, down = np.array([A.p_values(d, t) for t in grid]).T
    assert (np.diff(up) >= 0).all() and (np.diff(down) <= 0).all()
    lo, hi = A.ends(d, alpha)
    assert (lo is None) == (hi is None) == (A.p_values(d - d.max() - 1)[1] > alpha)
    if lo is None:
        return
    for null in (0.0, DELTA, -DELTA):
        up, down = A.p_values(d, null)
        assert (up <= alpha) == (lo > null) and (down <= alpha) == (hi < null)
    means = [np.mean(d[[bool(m >> i & 1) for i in range(len(d))]]) for m in range(1, 2 ** len(d))]
    assert min(abs(lo - m) for m in (*means, 0, DELTA, -DELTA)) < 1e-12
    assert min(abs(hi - m) for m in (*means, 0, DELTA, -DELTA)) < 1e-12


def test_an_interval_is_named_by_its_level():
    assert [A.level(a) for a in (0.025, 0.0125, 0.025 / 3, 0.025 / 9)] == ["95%", "97.5%", "98.3%", "99.4%"]


# ------------------------------------------------------------------------------------------------------- 3. families
def test_the_alphas_and_the_counts():
    assert (A.ALPHA["H1"], A.ALPHA["H2"], A.ALPHA["H4"], A.ALPHA["H5"]) == (0.025, 0.0125, 0.025 / 9, 0.0125)
    assert A.alpha_h3(["C3.1", "C3.2"]) == 0.0125 and A.alpha_h3(["C3.1", "C3.2", "C3.3"]) == 0.025 / 3
    assert A.planned(models=2, h3=3, stretch=False) == {"comparisons": 25, "tests": 100}


# ------------------------------------------------------------------------------------------------ 4. H2, H1, the title
AHEAD, BEHIND, UNCLEAR = cents(*range(20, 28)), cents(*range(-27, -19)), cents(-9, 8, -7, 6, -6, 7, -8, 9)
SENS = {"C2.1": {"mde": 0.0281, "power": 0.9988, "n": 120}, "C2.2": {"mde": 0.0422, "power": 0.8415, "n": 120}}
GAP = "the gap between a naive rule and a reference planner that knows the true demand and cost parameters"
UNABLE = ("This could not be checked with {}: with {} pairs, that test could not have rejected, whatever the differences were. "
          "Its estimate")


def h2(heuristic, pto, sens=None, **kw):
    return A.h2_sentences(A.compare(simple(heuristic), 0.0125), A.compare(simple(pto, b="pto"), 0.0125), sens or SENS, **kw)


def test_h2_holds():
    s = h2(AHEAD, cents(*range(30, 38)))
    assert s == ["Under equal, logged tuning budgets, these trained policies closed more of " + GAP + " than both a tuned base-stock "
                 "heuristic with expiry-triggered markdowns and a stochastic predict-then-optimise planner, on held-out "
                 "store-windows of a simulated grocery store (0.235, 97.5% interval 0.210 to 0.260; 0.335, 97.5% interval "
                 "0.310 to 0.360).",
                 UNABLE.format("the interquartile mean", 8) + "s were 0.235 against the tuned heuristic and 0.335 against the planner."]


def test_h2_without_a_markdown():
    """13.5: no perishable SKU has a price below list."""
    s = h2(AHEAD, AHEAD, markdowns=False)[0]
    assert " than both a tuned base-stock heuristic and a stochastic predict-then-optimise planner, on held-out" in s


def test_h2_when_a_classical_arm_is_ahead():
    head = "Under equal, logged tuning budgets, the tuned heuristic closed more of " + GAP + " than these trained policies"
    s = h2(BEHIND, AHEAD)[0]
    assert s.startswith(head) and "(0.235, 97.5% interval 0.210 to 0.260), while these policies closed more of the gap than the planner (0.235" in s
    s = h2(BEHIND, UNCLEAR)[0]
    assert s.startswith(head) and ") and these policies were not distinguished from the planner (0.000, 97.5% interval -0." in s
    assert any("Against the planner, the design could not establish" in x for x in h2(BEHIND, UNCLEAR))
    assert not any("could not establish" in x for x in h2(BEHIND, UNCLEAR, abstract=True)), "13.2: there it is printed in the results"
    assert any("With 5 pairs left, this test could not have rejected" in x for x in h2(BEHIND, cents(1, -2, 3, -4, 5)))
    s = h2(BEHIND, cents(*range(-37, -29)))[0]
    assert "the tuned planner and the tuned heuristic closed more of" in s and s.index("0.335") < s.index("0.235")
    s = h2(AHEAD, BEHIND)[0]
    assert "the tuned planner closed more of" in s and "while these policies closed more of the gap than the heuristic (0.235" in s


def test_h2_not_distinguished():
    s = h2(UNCLEAR, AHEAD)
    assert s[0].startswith("Under equal, logged tuning budgets, these trained policies were not distinguished from the tuned heuristic, on held-out")
    assert ") and were ahead of the planner (0.235, 97.5% interval 0.210 to 0.260)." in s[0]
    assert s[1] == ("Against the tuned heuristic, the design could not establish whether the difference lies within 0.05; it could detect "
                    "differences of about 0.028 with 120 pairs, of which 8 were left, and its equivalence test at 0.05 had power of about 0.999, "
                    "both worked out on development worlds.")
    s = h2(UNCLEAR, UNCLEAR)
    assert "not distinguished from either tuned classical arm, on" in s[0] and s[0].count("97.5% interval") == 2
    assert [x.split(",")[0] for x in s[1:]] == ["Against the tuned heuristic", "Against the planner"], "no yes, so nothing to check"


EQUIVALENT = ("The difference from the tuned heuristic was established to be smaller than 0.05, the smallest difference of interest, "
              "in either direction.")


def test_practical_equivalence_is_said_whichever_side_leads():
    for d in ([0.01] * 8, [-0.01] * 8, [0.0] * 8):
        s = h2(d, AHEAD)
        assert s[1] == EQUIVALENT and not any("could not establish" in x for x in s)


def test_too_few_pairs_left():
    s = h2(cents(1, 2, 3, 4, 5), AHEAD)
    assert "With 5 pairs left, this test could not have rejected, whatever the differences were." in s[1] and "detect" not in s[1]


MODELS = {"llm-A": {"name": "model-a", "date": "2027-02-01"}, "llm-B": {"name": "model-b", "date": "2027-02-02"}}


def h1(a, b, n=24, named=True, why=(), abstract=False):
    names = {m: x["name"] for m, x in MODELS.items()}
    study = {m: A.compare(simple(d, b=m, names=names), 0.025) if d is not None else None for m, d in (("llm-A", a), ("llm-B", b))}
    return A.h1_sentences(study, MODELS, {"llm-A": {"mde": 0.0588, "n": n}, "llm-B": {"mde": 0.0832, "n": n}},
                          {"llm-A": why, "llm-B": why}, named, abstract)


def test_h1():
    assert h1(AHEAD, AHEAD) == [("These policies also closed more of the gap than each prompted language model tested "
                                "(model-a, 2027-02-01; model-b, 2027-02-02).")]
    assert h1(AHEAD, AHEAD, named=False)[0].startswith("These policies also closed more of " + GAP + " than each")
    s = h1(cents(*range(-14, -6)), BEHIND)
    assert s[0].startswith("model-b (2027-02-02) closed more of the gap than these policies (0.235, 95% interval 0.")
    assert s[1].startswith("model-a (2027-02-01) closed more of the gap")
    s = h1(UNCLEAR, AHEAD)
    assert s == [("Against model-a, the difference was not distinguished; the design could detect differences of about 0.059 with 24 "
                 "pairs, of which 8 were left (7.8).")], "a model that the policies lead is not mentioned"
    s = h1([0.0] * 8, None, why=("the budget ran out",))
    assert s[0] == "Against model-a, the difference was not distinguished." and "established to be smaller than 0.05" in s[1]
    assert s[-1] == "There is no result against model-b, because the budget ran out."


@pytest.mark.parametrize("d, planned, ending", [
    (cents(1, -2, 3, -4, 5), 24, "with 5 pairs left, this test could not have rejected, whatever the differences were."),
    ([0.5], 24, "with one pair left, this test could not have rejected, whatever the differences were."),
    (cents(-1, 2, 3, 4, 5, 6), 6, "with six pairs, the test could establish a lead only if all six differences went the same way (7.8)."),
    (cents(-1, 2, 3, 4, 5, 6), 24, "with six pairs, the test could establish a lead only if all six differences went the same way (7.8)."),
    (cents(*[20, -20] * 12), 24, "the design could detect differences of about 0.059 with 24 pairs (7.8)."),
    (cents(*[20, -20] * 10), 24, "the design could detect differences of about 0.059 with 24 pairs, of which 20 were left (7.8).")])
def test_how_the_sentence_on_a_model_that_is_not_distinguished_ends(d, planned, ending):
    """13.2's ordered list, (b) to (d); (a) is in test_h1 and below."""
    assert h1(d, AHEAD, n=planned)[0] == "Against model-a, the difference was not distinguished; " + ending


def test_a_figure_of_7_8_that_is_no_claim_is_named_by_its_decision():
    """12.10 (A9): the decision that records it stands in the place of its number, and 13.2's other endings stay before it."""
    s = h2(UNCLEAR + [NAN] * 112, AHEAD, sens={"C2.1": "D-0012", "C2.2": "D-0012"})
    assert s[1] == ("Against the tuned heuristic, the design could not establish whether the difference lies within 0.05; it could detect "
                    "differences of about the value recorded in D-0012 with 120 pairs, of which 8 were left, and its equivalence test at 0.05 had "
                    "power of about the value recorded in D-0012.")
    for d, ending in ((UNCLEAR, (" (these policies minus the model 0.000, 95% interval -0.077 to 0.077); the detectable difference worked out before the "
                                 "test is on record in D-0013 (7.8).")), ([0.0] * 8, "."),
                      (cents(1, -2, 3, -4, 5), "; with 5 pairs left, this test could not have rejected, whatever the differences were."),
                      (cents(-1, 2, 3, 4, 5, 6), "; with six pairs, the test could establish a lead only if all six differences went the same way (7.8).")):
        model = A.compare(simple(d, b="llm-A", names={"llm-A": "model-a"}), 0.025)
        assert A.h1_sentences({"llm-A": model}, MODELS, {"llm-A": "D-0013"}, {}, True)[0] == "Against model-a, the difference was not distinguished" + ending


@pytest.mark.parametrize("n, printed", [(24, ["0.029", "0.057", "0.086", "0.114", "0.171"]), (8, ["0.049", "0.099", "0.148", "0.198", "0.297"]),
                                        (6, [""] * 5)])
def test_h1s_table_is_the_formula_of_7_8_and_no_data(n, printed):
    rows = A.h1_table(n)
    assert [(r["sigma_d"], r["pairs"]) for r in rows] == [(s, n) for s in ("0.05", "0.10", "0.15", "0.20", "0.30")]
    assert [r["detectable_difference"] for r in rows] == printed


def test_practical_equivalence_lost_to_an_arms_own_errors_ends_that_sentence_too():
    ns = np.full((8, 10), 0.5)
    ns[7] = [-0.6] + [5.6 / 9] * 9
    names = {"llm-A": "model-a"}
    s = A.compare(data(ns, [0.5] * 8, b="llm-A", names=names, crashed=[("ppo", (i, 0, 9)) for i in range(3)]), 0.025)
    assert s.main.above.fails == ("ppo",) and s.main.lead == "neither"
    said = A.h1_sentences({"llm-A": s}, MODELS, {}, {}, gap_named=True)
    assert said[0] == "Against model-a, the difference was not distinguished." and said[1] == s.equivalence()[0]
    assert "smaller than 0.05. This was no longer established once the 3 episodes that the trained policy lost" in said[1]


def test_a_model_that_the_policies_lead_has_its_sentences_in_the_results_alone():
    """12 pairs of one size: that rerun gives another result, and 13.2 has no sentence on a model that the policies lead."""
    flag = "This depends on the summary statistic: with the interquartile mean, the result is these policies not distinguished from model-b."
    assert flag in h1(UNCLEAR, [0.1] * 12) and flag not in h1(UNCLEAR, [0.1] * 12, abstract=True)
    assert flag in h1(AHEAD, [0.1] * 12, abstract=True)


@pytest.mark.parametrize("lacks, expected", [
    ([("not-run", None)] * 2, "the budget ran out"), ([("machine-lost", None)] * 2, "its episodes twice lost days to technical failures"),
    ([("programming-error", None)] * 2, "its episodes were lost to a programming error"),
    ([("machine-lost", "D-0001")] * 2, "a decision left its episodes out (D-0001)"),
    ([("other", "D-0002")] * 2, "it was no longer served"),
    (["oracle"] * 2, "episodes of the trained policies or of the reference arms were missing on its pairs"),
    (["gap"] * 2, "the reference gap was not above zero on its pairs"),
    ([("machine-lost", None), ("budget-stop", None)], "the budget ran out and its episodes twice lost days to technical failures")])
def test_the_reasons_why_a_model_has_no_result(lacks, expected):
    """In 2876's order, every reason that holds for at least one pair."""
    d = data([0.7, 0.7], [NAN if isinstance(x, tuple) else 0.5 for x in lacks], b="llm-A",
             gap=[[NAN if x == "oracle" else 0.0 if x == "gap" else 1.0] for x in lacks])
    causes = {p: x for p, x in zip(d.pairs, lacks, strict=True) if isinstance(x, tuple)}
    assert A.join(A.reasons(d, causes, {"D-0002": "it was no longer served"})) == expected
    assert A.compare(d, 0.025).main.n == 0


def test_the_title():
    yes, no = A.compare(simple(AHEAD), 0.0125), A.compare(simple(UNCLEAR), 0.0125)
    lead, tie, trail = (A.compare(simple(d, b="llm-A"), 0.025) for d in (AHEAD, UNCLEAR, BEHIND))
    assert A.title(yes, yes, {"llm-A": lead}) == {"tuning": True, "prompting": True}
    assert A.title(yes, yes, {"llm-A": tie}) == {"tuning": True, "prompting": False}
    assert A.title(yes, yes, {"llm-A": trail}) == A.title(yes, no, {"llm-A": lead}) == {"tuning": False, "prompting": False}
    assert A.title(yes, yes, {"llm-A": tie}, needs_h1=False) == {"tuning": True, "prompting": True}
    few = A.compare(simple(cents(1, 2, 3), b="llm-A"), 0.025)
    assert A.title(yes, yes, {"llm-A": few}, needs_h1=False) == {"tuning": False, "prompting": False}, "13.4 of v1.11.0: six pairs for each model"


# ----------------------------------------------------------------------------------------------- 4. an arm's own errors
MEANS = (0.49, 0.55, 0.56, 0.524, 0.70, 0.70, 0.70, 0.70)


def own_error(low, crashed=True):
    ns = np.array([[m + 0.01 * (k - 4.5) for k in range(10)] for m in MEANS])
    ns[7, 0] = low
    where = [("ppo", (3, 0, 9))]
    return A.compare(data(ns, [0.5] * 8, **{"crashed" if crashed else "lost": where}), 0.0125)


def changed(study):
    return {c.how.name for c in study.changes}


def test_ppo_loses_one_seed_on_one_pair_and_stays_ahead():
    s = own_error(0.60)
    assert (s.main.up.p, s.main.up.own, s.main.lead) == (2 / 256, {"ppo": 2 / 256}, "ahead")
    assert A.span(s.main.ends) == "0.019 to 0.200" and A.span(s.main.own_ends["ppo"]) == "0.012 to 0.200"
    assert s.taken_back() == [] and changed(s) == {"zero", "ten"}
    assert (s.reruns["iqm"].up.p, s.reruns["zero"].up.p, s.reruns["ten"].up.p) == (4 / 256, 4 / 256, 2 / 128)
    assert s.flags() == [("This depends on how missing episodes are scored and the pairs with all ten seeds: with missing episodes "
                         "scored 0 and only those pairs, the result is these policies not distinguished from the tuned heuristic.")]
    assert A.could_not_check(s.unchecked()) == [UNABLE.format("the interquartile mean", 8) + " was 0.126."]


def test_the_same_and_the_claim_falls():
    s = own_error(0.10)
    assert (s.main.up.p, s.main.up.own, s.main.lead) == (2 / 256, {"ppo": 4 / 256}, "neither") and s.flags() == s.unchecked() == []
    assert A.span(s.main.own_ends["ppo"]) == "-0.010 to 0.200"
    assert s.taken_back() == [("On the episodes it completed, the test favoured the trained policy. It no longer did once the one "
                              "episode that the trained policy lost to its own errors was scored at its lowest result (0.103, 97.5% interval "
                              "-0.010 to 0.200), so we do not make the claim.")]


def test_an_episode_lost_for_another_cause_is_only_flagged():
    for low, names, x in ((0.60, {"zero", "ten"}, 0.126), (0.10, {"zero", "ten", "lowest"}, 0.114)):
        s = own_error(low, crashed=False)
        assert s.main.lead == "ahead" and s.main.up.own == {} and s.taken_back() == [] and changed(s) == names
        assert A.could_not_check(s.unchecked()) == [UNABLE.format("the interquartile mean", 8) + f" was {x}."]


def test_only_the_favoured_arms_own_errors_are_scored():
    s = A.compare(data(np.full((8, 10), 0.4), [0.5] * 8, crashed=[("ppo", (3, 0, 9))]), 0.0125)
    assert s.main.lead == "behind" and s.main.down.own == {} and s.taken_back() == []
    other = np.full(9, 0.5)
    other[8] = 0.2
    s = A.compare(data(np.append(np.full(8, 0.4), 0.1), other, crashed=[("heuristic", (0, 0, 0))]), 0.0125)
    assert s.main.n == 8 and s.main.down.own.keys() == {"heuristic"}


def test_equivalence_is_under_the_same_condition():
    ns = np.full((8, 10), 0.5)
    ns[7] = [-0.6] + [5.6 / 9] * 9
    s = A.compare(data(ns, [0.5] * 8, crashed=[("ppo", (3, 0, 9))]), 0.0125)
    m = s.main
    assert (m.below.p, m.above.p, m.above.own, m.below.own) == (1 / 256, 1 / 256, {"ppo": 9 / 256}, {})
    assert m.lead == "neither" and not m.equivalent and changed(s) == {"NS_h"} and s.taken_back() == []
    assert s.reruns["NS_h"].above.own == {"ppo": 2 / 256} and s.reruns["zero"].above.own == s.reruns["ten"].above.own == {"ppo": 9 / 256}
    assert s.equivalence() == [("On the episodes completed, the difference from the tuned heuristic was smaller than 0.05. This was no "
                               "longer established once the one episode that the trained policy lost to its own errors was scored at "
                               "the lowest result, so we do not claim it.")]
    said = A.h2_sentences(s, A.compare(simple(AHEAD, b="pto"), 0.0125), SENS)
    assert said[1] == s.equivalence()[0] and not any("could not establish" in x for x in said)


def test_a_lead_that_turns_round_is_withdrawn_and_flagged():
    ns = np.full((16, 10), 0.5) + np.array([*cents(*range(1, 9)), *[0] * 8])[:, None]
    ns[0] = [-5.0] + [(5.1 + 5) / 9] * 9
    s = A.compare(data(ns, [0.5] * 16, crashed=[("ppo", np.s_[8:, 0, :])]), 0.0125)
    m = s.main
    assert (m.n, m.up.p, m.up.own, m.lead) == (8, 1 / 256, {"ppo": 65281 / 65536}, "neither")
    assert "the 80 episodes that the trained policy lost to its own errors were scored" in s.taken_back()[0]
    assert {h: s.reruns[h].lead for h in ("zero", "lowest", "ten")} == {"zero": "behind", "lowest": "behind", "ten": "neither"}
    said = ("This depends on how missing episodes are scored: with missing episodes scored 0 and missing episodes scored at the arm's lowest "
            "result, the result is the tuned heuristic ahead of these policies.")
    assert (s.flags(), s.flags(abstract=True)) == ([said + " Episodes filled in: 80 (programming-error 80)."], [said])


# ------------------------------------------------------------------------------------------------------------- 5. H4
X = np.log(2) * np.arange(4) / 3
T = np.arange(4) / 3


def curve_data(factor, ratio, *, noise=0.5, flat=None, level_gap=None, **kw):
    """Section 5's curves: demand level up, twelve pairs in six twins with opposite noise in currency."""
    d0 = np.repeat(100 + 5.0 * np.arange(6), 2)
    e = np.random.default_rng(7).normal(0, noise, (6, 4)) if noise else np.zeros((6, 4))
    e = np.stack([e, -e], 1).reshape(12, 4)
    gap = d0[:, None] * np.asarray(ratio)
    ns = (0.1 * d0[:, None] * np.asarray(factor) + e) / gap
    base = 0.5 if flat is None else flat
    policy, other = np.repeat((ns + base)[..., None], 10, 2), np.full((12, 4, 1), base)
    return data(policy, other, x=X, gap=gap, **kw)


CURVES = {1: (1 + 0 * T, 2**T), 2: (2**-T, 2**-T), 3: (1 - 0.45 * T, 4**-T), 4: (1 - 0.9 * T, 1.2**T), 5: (1 - 1.3 * T, 1 + 0 * T)}
NOMINAL = A.compare(simple([0.1] * 12), 0.0125)
Q = "Measured against each level's own reference gap, the trained policies' advantage over the tuned heuristic "


def curve(n, nominal=NOMINAL, **kw):
    return A.curve(curve_data(*CURVES[n], **kw), nominal, "s_D", "up")


@pytest.mark.parametrize("n, own, nominal, p_own, p_nominal", [
    (1, -0.072008, 0, 1 / 4096, None), (2, 0, -0.072008, None, 1 / 4096), (3, 0.173755, -0.064921, 1 / 4096, 1 / 4096),
    (4, -0.132202, -0.129843, 1 / 4096, 1 / 4096)])
def test_the_slopes_on_both_scales(n, own, nominal, p_own, p_nominal):
    c = curve(n).main
    assert c.slope == (pytest.approx(own, abs=1e-6), pytest.approx(nominal, abs=1e-6))
    for value, p, down, up in ((own, p_own, c.falls[0], c.rises[0]), (nominal, p_nominal, c.falls[1], c.rises[1])):
        if p is None:
            assert min(down.p, up.p) >= 0.5
        else:
            assert (down if value < 0 else up).p == p


@pytest.mark.parametrize("n, words, ratio", [
    (1, ("declined", "did not change by an amount the design could establish"), "2.000"),
    (2, ("did not change by an amount the design could establish", "declined"), "0.500"),
    (3, ("rose", "declined"), "0.250")])
def test_a_change_that_the_two_scales_do_not_share(n, words, ratio):
    s = curve(n).change_sentence()
    assert s.startswith(Q + words[0] + " as the demand level moved up (")
    assert f"Measured against the same pairs' gap without shift, it {words[1]} (" in s
    verdict = ("The two scales established opposite changes, so we do not say that the advantage declined or rose." if n == 3 else
               "A change was established on one scale only. That does not show that the two scales differ, and we do not say that the "
               "advantage declined or rose.")
    assert s.endswith(verdict + f" At the outermost level the reference gap was {ratio} times its size without shift.")


@pytest.mark.parametrize("ratio, nominal, up, down, joint", [(1, 0, 1, 1, "none"), (2, 0.151217, 1 / 4096, 1, "one"), (0.5, -0.075608, 1, 1 / 4096, "one")])
def test_a_difference_that_is_the_same_at_every_level_has_no_slope(ratio, nominal, up, down, joint):
    """What rounding leaves of a slope of zero is no slope, however many pairs it has the same sign on."""
    ns = np.full((12, 4, 10), 0.5) + (0.05 + 0.01 * np.arange(12))[:, None, None]
    d = data(ns, np.full((12, 4, 1), 0.5), x=X, gap=(100 + 5.0 * np.arange(12))[:, None] * ratio**T)
    c = A.curve(d, NOMINAL, "s_D", "up")
    assert c.main.slope == (0, pytest.approx(nominal, abs=1e-6)) and c.main.joint == joint
    assert [t.p for t in (*c.main.rises, *c.main.falls)] == [1, up, 1, down]
    assert np.all(c.seed_values()["T_k slope_own"] == 0)


def test_a_decline_on_both_scales():
    for n in (4, 5):
        s = curve(n).change_sentence()
        assert s.startswith("As the demand level moved up, the trained policies' advantage over the tuned heuristic declined (slope -0.")
        assert s.count("99.4% interval") == 2


def test_h4b():
    c = curve(4)
    assert (c.main.level[-1], c.main.level0[-1]) == (pytest.approx(0.008333, abs=1e-6), pytest.approx(0.01, abs=1e-9))
    assert c.main.under[0].p == c.main.under[1].p == 1 / 4096 and c.main.supported and c.main.category == "N"
    c = curve(5)
    assert c.main.supported and c.main.category == "B" and c.main.crossings == [pytest.approx(0.533190, abs=1e-6)]
    assert A.location("s_D", "up", c.main.crossings[0]) == pytest.approx(0.704361, abs=1e-6)
    assert not curve(1).main.supported
    small, unclear = A.compare(simple([0.04] * 12), 0.0125), A.compare(simple([0.1, -0.1] * 6), 0.0125)
    for n in CURVES:
        assert not curve(n, small).main.supported and not curve(n, unclear).main.supported
        assert curve(n, small).sentences()[0] == (
            "The nominal advantage was itself below 0.05, the smallest difference of interest, so H4's question of when it "
            "disappears does not arise. The curves below are descriptive.")


def test_the_size_of_the_nominal_advantage_has_to_hold_for_both_estimates():
    ns = np.full((8, 10), 0.555)
    ns[7] = [0.105] + [(5.55 - 0.105) / 9] * 9
    nominal = A.compare(data(ns, [0.5] * 8, crashed=[("ppo", (3, 0, 9))]), 0.0125)
    assert nominal.main.lead == "ahead" and nominal.main.up.own == {"ppo": 1 / 256}
    assert nominal.main.size == (pytest.approx(0.055), pytest.approx(0.049375))
    c = curve(4, nominal)
    assert not c.main.supported and c.sentences()[0] == (
        "On the episodes it completed, the trained policy's nominal advantage was 0.055, at least 0.05. With the one episode that it "
        "lost to its own errors scored at its lowest result, it was 0.049, below 0.05. We therefore do not count the advantage as "
        "one of practical size, and H4's question of when it disappears does not arise. The curves below are descriptive.")


def test_below_delta_on_the_levels_own_scale_only():
    c = A.curve(curve_data([1, 1, 0.9, 0.8], [1, 1, 1.5, 2]), NOMINAL, "s_D", "up")
    assert not c.main.supported and c.main.under[0].rejects and not c.main.under[1].rejects
    assert any(s == "At the outermost level the advantage was established below 0.05 on each level's own reference gap only, so H4b is "
               "not supported here." for s in c.sentences())


def test_the_pair_rule():
    gap = np.ones((12, 4))
    gap[2, 2] = 0
    d = curve_data(*CURVES[4])
    d.oracle[2, 2] = d.naive[2, 2]
    c = A.curve(d, NOMINAL, "s_D", "up")
    assert c.main.n == 11 and c.main.falls[0].p == c.main.falls[1].p == 1 / 2048
    assert c.left_out == [{"pair": d.pairs[2], "level": 2, "reason": "D is 0 or less"}]
    c = curve(4, lost=[("ppo", (2, 1, 9))])
    assert c.main.n == 12 and c.fewer_seeds == [{"pair": d.pairs[2], "level": 1, "seeds": 9}]
    c = curve(4, lost=[("heuristic", (2, 3, 0))])
    assert c.main.n == 11 and c.left_out[0]["level"] == 3 and "heuristic" in c.left_out[0]["reason"]


def test_the_heuristic_loses_its_episode_at_the_outermost_level():
    c = curve(4, crashed=[("heuristic", (0, 3, 0))])
    assert c.main.n == 11 and c.main.falls[0].p == 1 / 2048 and c.main.supported
    assert [t.own for t in (*c.main.falls, *c.main.under)] == [{"heuristic": 1 / 4096}] * 4
    d = curve_data(*CURVES[4], crashed=[("heuristic", (0, 3, 0))])
    for arm in ("ppo", "heuristic"):
        d.profit[arm][5, 3] -= 2 * d.oracle[5, 3]
    c = A.curve(d, NOMINAL, "s_D", "up")
    assert {t.p for t in (*c.main.falls, *c.main.under)} == {1 / 2048}
    assert [t.own for t in (*c.main.falls, *c.main.under)] == [{"heuristic": 2049 / 4096}] * 4
    assert c.main.changes == ("none", "none") and not c.main.supported
    assert any("the test favoured the tuned heuristic. It no longer did once the one episode that the tuned heuristic lost to its own "
               "errors was scored at its lowest result (0." in s for s in c.sentences())


@pytest.mark.parametrize("points, ahead, last, category, crossings", [
    ((0.10, 0.04, -0.02), True, "below", "B", [1.6667]), ((0.10, 0.04, 0.02), True, "above", "N", []),
    ((0.10, 0.04, 0.02), True, None, "N", []), ((-0.02, 0.04, 0.10), False, "above", "R", [0.3333]),
    ((0.02, 0.04, 0.10), False, "above", "R", []), ((0.02, 0.04, 0.03), False, None, "U", []),
    ((0.02, -0.01, -0.02), False, "below", "U", [0.6667]), ((0.10, -0.02, 0.03), True, "above", "M", [0.8333, 1.4]),
    ((0.10, -0.02, 0.03), False, "above", "M", [0.8333, 1.4]), ((-0.01, 0.04, 0.03), True, None, "Z", [0.2]),
    ((0, 0.04, 0.03), True, "above", "Z", [0.0]), ((-0.01, 0.04, -0.03), True, None, "M", [0.2, 1.5714])])
def test_the_categories(points, ahead, last, category, crossings):
    got = A.categorise(np.array(points), np.arange(3.0), ahead, last == "above")
    assert got == (category, [pytest.approx(x, abs=1e-4) for x in crossings])


HEUR, POL = "At the outermost level the tuned heuristic was established ahead.", "At the outermost level the trained policy was established ahead."
NOT_POL = ("At the outermost level the trained policy was not established ahead, so that its advantage remained there is an estimate and not an "
           "established result.")
NOT_HEUR = "At the outermost level the tuned heuristic was not established ahead."
BOTH = ("The decline, and the advantage at the outermost level falling below 0.05, were both established, against each level's own "
        "reference gap and against the gap without shift.")
ON_THIS_CURVE = ("On this curve's pairs the decline, and an advantage below 0.05 at the outermost level, were both established, against each level's "
                 "own reference gap and against the gap without shift.")


BOOT = {"lo": 1.5, "hi": None, "beyond": 0.034}


def category_sentences(points, ahead, last, supported=False, **kw):
    return A.category_sentences(points, np.arange(3.0), "d_L", "up", ahead, last, supported, c21="0.100, 97.5% interval 0.050 to 0.150",
                                boot=BOOT, **kw)


def test_a_crossing_without_an_interval_says_so():
    def last_words(points, x, ahead, last):
        return A.category_sentences(points, np.log(x), "s_b", "up", ahead, last, False, c21="x")[0].split("above that of the")[-1]
    assert last_words((-0.02, 0.04, 0.10), [1, 2**1.5, 4], False, "above").endswith(
        "it moved ahead from an estimated s_b = 1.414 (a point estimate, given without an interval), and was established ahead at the outermost level.")
    assert "; point estimates, given without intervals). We report the curve and give no single break-even." in last_words(
        (0.10, -0.02, 0.03), [1, 2, 4], True, "above")


def test_the_sentence_for_the_outermost_level():
    for points, ahead, last, said in [
            ((0.10, 0.04, -0.02), True, "below", HEUR), ((0.10, 0.04, -0.02), True, None, NOT_HEUR), ((0.10, 0.04, 0.02), True, "above", POL),
            ((0.10, 0.04, 0.02), True, None, NOT_POL), ((-0.02, 0.04, 0.10), False, "above", None), ((0.02, 0.04, 0.03), False, None, None),
            ((0.02, -0.01, -0.02), False, "below", HEUR), ((0.10, -0.02, 0.03), True, "above", POL),
            ((-0.01, 0.04, 0.03), True, None, None), ((0, 0.04, 0.03), True, "above", POL)]:
        s = category_sentences(points, ahead, last)
        assert [x for x in s if x.startswith("At the outermost level")] == ([said] if said else []), points
        assert not any(x.startswith("At the outermost level") for x in category_sentences(points, ahead, last, outermost=False))
    for points in ((0.10, -0.02, 0.03), (-0.01, 0.04, 0.03)):
        s = category_sentences(points, True, None, supported=True)
        assert ON_THIS_CURVE in s and BOTH not in s
    s = category_sentences((0.10, 0.04, 0.02), True, None, supported=True)
    assert len(s) == 2 and s[1] == NOT_POL, "N has the words on H4b in its own sentence"
    assert category_sentences((0.10, 0.04, -0.02), True, "below", supported=True) == [
        ("Under the lead time moved up, the trained policy's advantage over the tuned heuristic reached zero at an estimated d_L = +1.667 "
        "days (95% interval d_L = +1.500 days to beyond the range; in 3.4% of bootstrap resamples it did not reach zero within the "
        "range)."), HEUR, BOTH]
    s = category_sentences((0.02, 0.04, 0.10), False, "above")
    assert s == [("Without shift, the trained policy was not established ahead of the tuned heuristic (0.100, 97.5% interval 0.050 to "
                 "0.150). Under the lead time moved up its estimated advantage was above zero at every level, so there is no "
                 "crossing, and it was established ahead at the outermost level.")]
    s = category_sentences((-0.01, 0.04, 0.03), True, None)
    assert s == [("On all test pairs the trained policy was established ahead of the tuned heuristic without shift (0.100, 97.5% "
                 "interval 0.050 to 0.150), but on the pairs of this curve its advantage without shift was not above zero (-0.010). "
                 "No break-even is defined for the lead time moved up.")]


def test_the_summary():
    empty = data(np.full((4, 4, 1), NAN), np.full((4, 4, 1), 0.5), x=X)
    c = [curve(4), A.curve(empty, NOMINAL, "d_L", "up")]
    assert c[1].sentences() == ["No pair of the lead time moved up was left, so there is no result and no category."]
    first, second, gap = A.summary(c, held=["d_L up"])
    assert gap == A.WORDS["of H4"], "5.4: the last sentence, whatever the result"
    assert first.startswith("Of the 2 family-directions that ran, of nine planned, the advantage was established to decline in 1 and to "
                            "rise in 0 (H4a). In 0 one scale alone established a change, and in 0 the two established opposite "
                            "changes. H4b was supported for 1. By category, 0 showed a break-even within the range, 1 none within the "
                            "range, 0 an advantage established at the outermost level but not without shift, 0 no advantage established without "
                            "shift or at the outermost level and 0 a non-monotone curve, and 1 had no pair left and so no result.")
    assert second.startswith("Leaving out the lead time moved up, whose change may partly be built into the design (section 4.3), the "
                             "advantage was established to decline in 1 and to rise in 0 of 1,") and "no pair left" not in second
    assert "on the curve's own pairs" not in first
    *short, gap = A.summary(c, held=["d_L up"], abstract=True)
    assert gap == A.WORDS["of H4"] and len(short) == 2 and all(s.endswith("H4b was supported for 1.") for s in short) and short[0] == first[:len(short[0])]
    ran = A.summary(c, held=[], cut={"d_L down": "D-0007", "s_c up": "D-0008"})
    assert ran[-2] == "Not run, of the nine planned: the lead time moved down (D-0007), books that misstate the unit cost moved up (D-0008)."
    minus = [A.curve(curve_data([-0.1, 0.4, 0.4, 0.4], [1] * 4), NOMINAL, "s_D", "up")]
    assert minus[0].main.category == "Z" and "1 an estimated advantage at or below zero without shift on the curve's own pairs" in A.summary(minus, held=[])[0]


def test_against_the_planner():
    nominal = A.compare(simple([0.1] * 12, b="pto"), 0.0125)
    unclear = A.compare(simple([0.1, -0.1] * 6, b="pto"), 0.0125)
    for shape in CURVES.values():
        for base in (nominal, unclear):
            c = A.curve(curve_data(*shape, b="pto"), base, "s_D", "up")
            for s in c.sentences():
                assert s.startswith("Secondary analysis: ") and "heuristic" not in s
                rest = s.replace("was not established ahead of the planner", "").replace("was established ahead of the planner", "")
                assert "established" not in rest and "ahead" not in rest, s
    s = A.category_sentences((-0.02, 0.04, 0.10), np.arange(3.0), "d_L", "up", False, "above", False, c21="x", other="pto")
    assert "was found above the planner at the 99.4% level at the outermost level" in s[0]
    s = A.category_sentences((0.02, 0.04, 0.03), np.arange(3.0), "d_L", "up", False, None, False, c21="x", other="pto")
    assert "was not found above the planner at the 99.4% level" in s[0]
    s = A.category_sentences((0.10, 0.04, -0.02), np.arange(3.0), "d_L", "up", True, "below", False, c21="x", other="pto", boot=BOOT)
    assert "Secondary analysis: At the outermost level the planner was found above the trained policy at the 99.4% level." in s
    s = A.category_sentences((0.10, 0.04, -0.02), np.arange(3.0), "d_L", "up", True, None, False, c21="x", other="pto", boot=BOOT)
    assert s[1] == "Secondary analysis: At the outermost level the planner was not found above the trained policy at the 99.4% level."
    s = A.category_sentences((0.10, 0.04, 0.02), np.arange(3.0), "d_L", "up", True, None, False, c21="x", other="pto")
    assert s[1] == ("Secondary analysis: At the outermost level the trained policy was not found above the planner at the 99.4% level, so that its "
                    "advantage remained there is an estimate and not a result found at the 99.4% level.")
    assert c.sentences(abstract=True) == A.summary([c], held=[], abstract=True) == []


@pytest.mark.parametrize("family, up, down", [("s_b", 2, 0.5), ("s_D", 1, -0.5), ("f_S", 2, 0.5), ("s_c", 1, -0.5)])
def test_a_location_is_printed_in_the_familys_own_factor(family, up, down):
    assert A.location(family, "up", np.log(2)) == pytest.approx(up) and A.location(family, "down", np.log(2)) == pytest.approx(down)
    for direction, value in (("up", up), ("down", down)):
        assert A.shift_size(family, value) == (direction, pytest.approx(np.log(2)))
    assert A.location("d_L", "up", 3) == 3 and A.shift_size("d_L", 3) == ("up", 3)


def test_the_bootstrap_of_a_location():
    b = A.bootstrap(curve_data(*CURVES[5], noise=0))
    assert (b["lo"], b["hi"]) == (pytest.approx(0.533190, abs=1e-6),) * 2 and b["beyond"] == 0
    assert A.bootstrap(curve_data(*CURVES[1], noise=0))["beyond"] == 1
    assert A.quantiles([1.0] * 97 + [np.inf] * 3) == (1.0, None) and A.quantiles([1.0] * 98 + [np.inf] * 2) == (1.0, 1.0)


def test_both_intervals_are_kept_where_an_own_error_is_scored():
    """W20: «Both p-values and both intervals are printed», the outermost level's included."""
    o = curve(4, crashed=[("heuristic", (0, 3, 0))]).main
    assert [A.span(e, 4) for e in o.ends] == ["-0.1414 to -0.1230", "-0.1390 to -0.1200"]
    assert [A.span(e) for e in o.outer_ends] == ["0.004 to 0.013", "0.005 to 0.015"]
    slope, slope0, outer, outer0 = o.own_ends["heuristic"]
    assert (A.span(slope, 4), A.span(slope0, 4)) == ("-0.1402 to -0.1242", "-0.1390 to -0.1207")
    assert (A.span(outer), A.span(outer0)) == ("0.005 to 0.012", "0.006 to 0.014") and o.own_ends.keys() == {"heuristic"}


# ------------------------------------------------------------------------ a rerun that could not have rejected (event 2917)
def test_the_smallest_p_value_that_a_number_of_pairs_can_give():
    for n, iqm in ((6, 2 / 64), (7, 2 / 128), (8, 4 / 256), (9, 4 / 512), (10, 4 / 1024), (11, 4 / 2048), (12, 8 / 4096), (16, 16 / 65536)):
        d = np.arange(1, n + 1) / 100
        assert A.p_values(d)[0] == 2.0**-n and A.p_values(d, stat="iqm")[0] == iqm
        for alpha in (0.025, 0.0125, 0.025 / 3, 0.025 / 9):
            assert A.could_reject(n, alpha) == (2.0**-n <= alpha) and A.could_reject(n, alpha, "iqm") == (iqm <= alpha)
    least = [next(n for n in range(1, 20) if A.could_reject(n, alpha, "iqm")) for alpha in (0.025, 0.0125, 0.025 / 3, 0.025 / 9)]
    assert least == [7, 9, 9, 11] and not A.could_reject(0, 0.025) and A.could_reject(17, 0.025 / 9, "iqm")


def test_six_pairs_and_the_interquartile_mean():
    """Case (a): the main analysis supports H1, and that rerun could not have."""
    said = h1([0.20 + 0.01 * i for i in range(6)], [0.30 + 0.01 * i for i in range(6)], n=6)
    assert said[0].startswith("These policies also closed more of the gap than each prompted language model tested")
    assert said[1:] == [UNABLE.format("the interquartile mean", 6) + "s were 0.225 against model-a and 0.325 against model-b."]


def test_seven_pairs_where_the_rerun_could_have_rejected():
    """Case (b): W9's flag, since the rerun could have given 2/128 and gave 8/128."""
    s = A.compare(simple([0.10] * 7), 0.025)
    assert (s.main.up.p, s.reruns["iqm"].up.p) == (1 / 128, 8 / 128) and s.unchecked() == []
    assert s.flags() == [("This depends on the summary statistic: with the interquartile mean, the result is these policies not "
                         "distinguished from the tuned heuristic.")]


def ten_pairs(c21, bound=1.5):
    """Curve 4 with the last two pairs undefined at level 1. bound: C2.1's hindsight gap, as a multiple of its oracle gap."""
    d = curve_data(*CURVES[4])
    d.oracle[10:, 1] = d.naive[10:, 1]
    return A.curve(d, A.compare(simple(c21, bound=bound), 0.0125), "s_D", "up")


SLOPES = "-0.1322 for the slope against each level's own reference gap, -0.1298 for the slope against the gap without shift"


def test_a_curve_on_ten_pairs():
    """Case (c): every yes of the curve is out of that rerun's reach."""
    c = ten_pairs([0.10 + 0.01 * i for i in range(12)])
    assert c.main.n == 10 and c.main.supported and c.main.category == "N" and c.main.last == "above" and c.flags() == []
    assert c.sentences()[-1] == UNABLE.format("the interquartile mean", 10) + (
        f"s were {SLOPES}, 0.008 at the outermost level against its own reference gap and 0.010 at the outermost level against the "
        "gap without shift.")
    assert A.mark(c.reruns["iqm"]) == "could not have rejected" and A.mark(c.reruns["NS_h"]) == ""


def seeds_missing(d, pairs):
    """ppo at 0.5 + d with every training seed alike, and one of them missing on the first `pairs` pairs."""
    ns = np.repeat(0.5 + np.array(d)[:, None], 10, 1)
    return A.compare(data(ns, [0.5] * len(d), b="llm-A", lost=[("ppo", (i, 0, 9)) for i in range(pairs)]), 0.025)


def test_the_pairs_with_all_ten_seeds_are_too_few_or_none():
    """Case (d), and (g) with the estimate on the other side."""
    eight = [0.20 + 0.01 * i for i in range(8)]
    s = seeds_missing(eight, 3)
    assert s.main.lead == "ahead" and s.reruns["ten"].n == 5 and s.flags() == []
    assert A.could_not_check(s.unchecked()) == [UNABLE.format("the pairs with all ten seeds", 5) + " was 0.250."]
    s = seeds_missing(eight, 8)
    assert s.main.lead == "ahead" and s.flags() == [] and A.mark(s.reruns["ten"]) == "no pair left"
    assert A.could_not_check(s.unchecked()) == ["This could not be checked with the pairs with all ten seeds: no pair was left for it."]
    s = seeds_missing([0.20 + 0.01 * i for i in range(19)] + [-0.01, -0.02, -0.03, -0.04, -0.05], 19)
    assert s.main.lead == "ahead" and s.reruns["ten"].n == 5
    assert A.could_not_check(s.unchecked()) == [UNABLE.format("the pairs with all ten seeds", 5) + " was -0.030, on the other side of zero."]


def test_h4b_where_another_condition_fails_too():
    """Case (e): the slope could not have been established, and C2.1's estimate falls below delta: W9's flag for H4b."""
    c21 = [0.041 + 0.001 * i for i in range(9)] + [0.10, 0.11, 0.12]
    for bound, what, how in ((1.0, "the summary statistic", "the interquartile mean"),
                             (1.5, "the normaliser and the summary statistic", "the hindsight bound in the normaliser and the interquartile mean")):
        c = ten_pairs(c21, bound)
        assert c.main.supported and c.flags() == [
            f"This depends on {what}: with {how}, the result is H4b not supported (section 1, condition 1)."]
        assert c.sentences()[-2:] == [*c.flags(), (UNABLE.format("the interquartile mean", 10) + f"s were {SLOPES} and 0.008 at the "
                                                   "outermost level against its own reference gap.")]


def test_nothing_is_said_where_the_main_analysis_gives_no_yes():
    """Case (f): the mark in the table alone."""
    s = A.compare(simple(UNCLEAR), 0.0125)
    assert s.main.lead == "neither" and s.flags() == s.unchecked() == [] and A.mark(s.reruns["iqm"]) == "could not have rejected"
    ns = np.repeat(0.5 + np.array(UNCLEAR)[:, None], 10, 1)
    s = A.compare(data(ns, [0.5] * 8, lost=[("ppo", (i, 0, 9)) for i in range(8)]), 0.0125)
    assert s.unchecked() == [] and A.mark(s.reruns["ten"]) == "no pair left"


def test_h4b_where_only_the_nominal_comparison_lacks_an_episode():
    c = curve(4, own_error(0.60, crashed=False))
    assert c.main.supported and c.flags() == [
        ("This depends on how missing episodes are scored and the pairs with all ten seeds: with missing episodes scored 0 and only "
        "those pairs, the result is H4b not supported (section 1, condition 1).")]
    assert c.sentences()[-1] == UNABLE.format("the interquartile mean", 8) + " was 0.126 without shift."


def test_the_estimate_favours_the_arm_that_the_sentence_calls_ahead():
    said = h2(cents(*range(-27, -19)), cents(*range(30, 38)))
    assert said[-1] == UNABLE.format("the interquartile mean", 8) + (
        "s were 0.235 for the tuned heuristic against these policies and 0.335 against the planner.")


def test_two_yeses_with_one_estimate_and_a_rerun_without_a_pair():
    s = A.compare(simple([0.01] * 8), 0.0125)
    assert s.main.lead == "ahead" and s.main.equivalent
    assert A.could_not_check(s.unchecked()) == [UNABLE.format("the interquartile mean", 8) + " was 0.010."]
    d = simple([0.20 + 0.01 * i for i in range(8)])
    d.hindsight[:] = NAN
    s = A.compare(d, 0.025)
    assert s.main.lead == "ahead" and s.flags() == []
    assert A.could_not_check(s.unchecked()) == ["This could not be checked with the hindsight bound in the normaliser: no pair was left for it."]


def test_the_second_seed_of_the_nominal_comparison_alone():
    d = np.random.default_rng(4).normal(0.05, 0.1, 24)
    ends = [A.ends(d, 0.0125, seed)[0] for seed in (A.SEED, A.SECOND)]
    nominal = A.compare(simple(10 * (d - sum(ends) / 2)), 0.0125)
    assert (nominal.main.up.p, nominal.second.up.p) == (pytest.approx(0.01262, abs=1e-5), pytest.approx(0.01240, abs=1e-5))
    c = curve(4, nominal)
    assert not c.main.supported and not c.main.drawn and c.flags()[0] == (
        "This result is Monte Carlo-unstable: a second set of sign vectors gives H4b supported (section 1, condition 1).")


# ------------------------------------------------------------------------------------------------------- S5's denominators
def test_a_rerun_lists_the_pairs_that_its_own_denominator_leaves_out():
    low = np.zeros((9, 1))
    low[2] = -1.5
    d = simple([0.1] * 9, naive=low)
    d.hindsight[5] = NAN
    s, how = A.compare(d, 0.0125), {h.name: h for h in A.RERUNS}
    assert (s.main.n, s.reruns["share"].n, s.reruns["NS_h"].n) == (9, 8, 8) and A.left_out(d) == []
    assert A.left_out(d, how["share"]) == [{"pair": d.pairs[2], "level": 0, "reason": "J_oracle is 0 or less"}]
    assert A.left_out(d, how["NS_h"]) == [{"pair": d.pairs[5], "level": 0, "reason": "no episode of hindsight"}]
    assert s.reruns["iqm"].up.p == 46 / 512 and changed(s) == {"iqm"} and s.unchecked() == []
    assert s.flags() == [("This depends on the summary statistic: with the interquartile mean, the result is these policies not "
                         "distinguished from the tuned heuristic.")]


def test_the_points_of_the_interquartile_means_rerun():
    """Its curve is made of interquartile means, so its category can differ. A category is no classification of W9."""
    last = cents(*[-1] * 10, 20, 20)
    ns = np.stack([np.full(12, 0.10), np.full(12, 0.05), last], 1)[..., None]
    c = A.curve(data(ns, np.zeros((12, 3, 1)), x=(0.0, 1.0, 2.0)), A.compare(simple(cents(*range(10, 22))), 0.0125), "s_D", "up")
    iqm = c.reruns["iqm"]
    assert c.main.level == pytest.approx([0.10, 0.05, 0.025]) and (c.main.category, c.main.crossings) == ("N", [])
    assert iqm.level == pytest.approx([0.10, 0.05, -0.01]) and (iqm.category, iqm.crossings) == ("B", [pytest.approx(11 / 6)])
    assert (c.main.falls[0].p, iqm.falls[0].p) == (14 / 4096, 44 / 4096) and c.flags() == []


def test_a_crossing_in_category_u_is_noted_as_not_established():
    def cell(nominal):
        ns = np.tile(np.array([0.02, -0.01, -0.02])[None, :, None], (12, 1, 1))
        c = A.curve(data(ns, np.zeros((12, 3, 1)), x=(0.0, 1.0, 2.0)), nominal, "s_D", "up")
        return c.main.category, A.curve_row(c, c.main)["crossings"]
    assert cell(A.compare(simple(UNCLEAR), 0.0125)) == ("U", "s_D = 0.948 (not established)")
    assert cell(NOMINAL) == ("B", "s_D = 0.948")


def test_the_ten_seed_values_of_a_curve():
    k = np.arange(10)
    ns = np.stack([np.stack([0.5 + 0.01 * k + 0.1 * pair, 0.305 + 0.02 * k]) for pair in (0, 1)])
    c = A.curve(data(ns, np.full((2, 2, 1), 0.4), x=(0.0, 1.0), gap=[[1, 2], [1, 2]], lost=[("ppo", (1, 1, 9))]), NOMINAL, "s_D", "up")
    got = c.seed_values()
    assert {what: [round(float(v[i]), 4) for i in (0, 8, 9)] for what, v in got.items()} == {
        "T_k slope_own": [-0.245, -0.165, -0.105], "T_k slope_nominal": [-0.34, -0.1, -0.02], "T_k outermost_own": [-0.095, 0.065, 0.085],
        "T_k outermost_nominal": [-0.19, 0.13, 0.17], "IQM of NS outermost": [0.305, 0.465, 0.485]}
    assert [int((v > 0).sum()) for v in got.values()] == [0, 0, 5, 5, 10]


def test_a_seed_without_its_episode_at_the_middle_level():
    """12.11, place 5 (7.2): the pair is out of that seed's slope, and not out of its value at the outermost level."""
    ns = np.full((2, 3, 10), 0.5)
    ns[0, 2] = 0.4
    c = A.curve(data(ns, np.full((2, 3, 1), 0.3), x=(0.0, 1.0, 2.0), lost=[("ppo", (1, 1, 9))]), NOMINAL, "s_D", "up")
    got = c.seed_values()
    for scale in ("own", "nominal"):
        assert got[f"T_k slope_{scale}"] == pytest.approx([-0.025] * 9 + [-0.05]) and got[f"T_k outermost_{scale}"] == pytest.approx([0.15] * 10)


# ------------------------------------------------------------------------------- 12.6: what rounding leaves of zero (X7)
THREE, TWELVE = [0.1, 0.2, -0.3] * 4, [0.9, -0.9, 0.1, 0.9, 0.2, -0.9, -0.9, -0.3, 0.1, 0.9, -0.3, 0.2]  # each has the mean 0


def test_scores_of_both_signs_whose_mean_is_zero():
    """S1: the size of a pair's scores is the mean of the seeds' absolute scores, and not the size of their mean."""
    seeds = [0.1, 0.2, -0.3, 0.1, 0.2, -0.3, 0.7, -0.6, -0.1, 0]
    s = A.compare(data(np.tile(seeds, (12, 1)), np.zeros(12)), 0.0125)
    assert (s.main.up.p, s.main.down.p, s.main.estimate, s.main.lead) == (1, 1, 0, "neither")
    assert s.main.below.p == s.main.above.p == 1 / 4096 and s.main.equivalent
    assert s.seed_values()["T_k"] == pytest.approx(seeds) and (s.seed_values()["T_k"] > 0).sum() == 5


def test_differences_whose_mean_is_zero():
    """S2: in the main analysis and with the interquartile mean."""
    s = A.compare(simple(TWELVE), 0.0125)
    assert s.main.estimate == 0 == s.reruns["iqm"].estimate and s.main.up.p == s.main.down.p == 537 / 1024


@pytest.mark.parametrize("first, others, arm", [(THREE, 0.05, 0.0), ([0.1 + 0.2] * 12, 0.35, 0.3)])
def test_a_training_seed_whose_value_is_zero(first, others, arm):
    """T1 and T2, and T3 for a curve: the pairs' differences come first, then their mean. In T2 each difference is a remainder."""
    ns = np.full((12, 10), others)
    ns[:, 0] = first
    t = A.compare(data(ns, [arm] * 12), 0.0125).seed_values()["T_k"]
    assert t[0] == 0 and t[1:] == pytest.approx([0.05] * 9) and (t > 0).sum() == 9

    curved = np.full((12, 3, 10), others)
    curved[:, :, 0] = arm if arm == 0 else first[0]
    curved[:, 2, 0] = first
    got = A.curve(data(curved, np.full((12, 3, 1), arm), x=(0.0, 1.0, 2.0), gap=[[1, 1, 2]] * 12), NOMINAL, "s_D", "up").seed_values()
    for what, rest in (("slope_own", 0), ("slope_nominal", 0.025), ("outermost_own", 0.05), ("outermost_nominal", 0.1)):
        v = got[f"T_k {what}"]
        assert v[0] == 0 and v[1:] == pytest.approx([rest] * 9) and (v > 0).sum() == (9 if rest else 0), what


def test_a_resample_in_which_the_advantage_is_zero():
    """R1 and R2: a pair's scores are those of the training seeds drawn there, and both means have the resample's weights."""
    d = np.array([[0.1, last] for last in (0.6, 0.1, -0.7, 0, 0, 0)])[..., None]
    b = A.bootstrap(data(0.5 + d, np.full((6, 2, 1), 0.5), x=(0.0, 1.0)))
    assert (b["lo"], b["hi"]) == (pytest.approx(2 / 9), None) and b["beyond"] == pytest.approx(11 / 27, abs=0.014)
    ns = np.full((12, 2, 10), 0.4)
    ns[:, 1, 5:] = 0.2
    c = A.curve(data(ns, np.full((12, 2, 1), 0.3), x=(0.0, 1.0)), NOMINAL, "d_L", "up")
    b = A.bootstrap(c.data)
    assert (c.main.category, c.main.crossings) == ("B", [pytest.approx(1)])
    assert (b["lo"], b["hi"]) == (pytest.approx(5 / 8), None) and b["beyond"] == pytest.approx(386 / 1024, abs=0.014)


def test_a_level_whose_mean_is_zero_is_not_above_zero():
    """L1, in the main analysis, in the interquartile mean's rerun and in the table of points."""
    ns = np.stack([np.full(12, 0.10), np.full(12, 0.05), TWELVE], 1)[..., None]
    c = A.curve(data(ns, np.zeros((12, 3, 1)), x=(0.0, 1.0, 2.0)), A.compare(simple(cents(*range(10, 22))), 0.0125), "s_D", "up")
    for o in (c.main, c.reruns["iqm"]):  # C2.1 is ahead in both
        assert (o.level[-1], o.category, o.crossings) == (0, "B", [2])
    assert [(r["own"], r["nominal"]) for r in A.point_rows(c)][-1] == ("0.000", "0.000")


@pytest.mark.parametrize("less, supported", [(0, True), (6e-12, True), (2.4e-11, False)])
def test_a_nominal_advantage_of_exactly_delta(less, supported):
    """D1: an estimate that is below delta by no more than 1e-12 counts as delta (section 1, condition 1)."""
    c = curve(4, A.compare(simple([0.01, 0.02, 0.03, 0.04, 0.05, 0.05, 0.05, 0.05, 0.06, 0.07, 0.08, 0.09 - less]), 0.0125))
    small = "The nominal advantage was itself below 0.05, the smallest difference of interest, so H4's question"
    assert c.nominal.main.lead == "ahead" and c.main.supported == supported
    assert c.sentences()[0].startswith(small) == (not supported) and ("declined and fell below 0.05 by the outermost level" in c.sentences()[0]) == supported


# ------------------------------------------------------------------------------------------- 12.11: two new sentences
OTHER = "Measured against the same pairs' gap without shift, this curve would be in the category "


def of_two_minds(nominal, b, *rest, half=6):
    """At level 1 the policies lead by 0.05 on half of the pairs, whose gap is three times as large, and are behind by 0.10 on the others, whose gap has stayed."""
    ns = np.array([[0.10, 0.05, *rest]] * half + [[0.10, -0.10, *rest]] * half)[..., None]
    gap = [[1, 3, *[1] * len(rest)]] * half + [[1] * ns.shape[1]] * half
    return A.curve(data(ns, np.zeros_like(ns), b=b, x=np.arange(ns.shape[1]), gap=gap), A.compare(simple(nominal, b=b), 0.0125), "d_L", "up")


@pytest.mark.parametrize("b, voice", [("heuristic", ""), ("pto", "Secondary analysis: ")])
def test_another_category_against_the_gap_without_shift(b, voice):
    """Place 3 (8.5)."""
    c = of_two_minds([0.1] * 12, b)
    assert (c.main.level[-1], c.main.level0[-1]) == (pytest.approx(-0.025), pytest.approx(0.025))
    assert (c.main.category, c.main.crossings) == ("B", [pytest.approx(0.8)])
    s = c.sentences()
    assert s[next(i for i, x in enumerate(s) if "reached zero at an estimated" in x) + 1] == voice + OTHER + "N (no break-even within the range)."
    assert not any(OTHER in x for x in c.sentences(abstract=True))
    c = of_two_minds([0.1, -0.1] * 6, b, 0.03)
    ahead = "found above the planner at the 99.4% level at the outermost level but not established ahead without shift" if voice else (
        "established ahead at the outermost level but not without shift")
    assert c.main.category == "M" and [x for x in c.sentences() if OTHER in x] == [voice + OTHER + f"R ({ahead})."]
    assert not any(OTHER in x for n in CURVES for x in curve(n).sentences()), "the same category on both scales"


@pytest.mark.parametrize("b, voice", [("heuristic", ""), ("pto", "Secondary analysis: ")])
def test_the_break_evens_interval_has_the_warning_for_few_seeds(b, voice):
    """7.3: "so `s*` intervals are too narrow". Row 69 of 12.9; the cases are in section 3 of T3.7d-expected.md."""
    warned = f"{voice}With 5 evaluation seeds per world, the within-world variance is understated by a factor of about 0.80, so this interval is too narrow."
    c = of_two_minds([0.1] * 10, b, half=5)
    s, short = c.sentences(), c.sentences(abstract=True)
    at = next(i for i, x in enumerate(s) if "reached zero at an estimated" in x)
    assert c.main.category == "B" and s[at + 1:at + 3] == [warned, voice + OTHER + "N (no break-even within the range)."] and s.count(warned) == 1
    assert short.count(warned) == (0 if voice else 1) and (voice or short[short.index(warned) - 1] == s[at])
    no_crossing = A.curve(data([[0.10, 0.08]] * 10, np.zeros((10, 2, 1)), b=b, x=(0.0, 1.0)), A.compare(simple([0.1] * 10, b=b), 0.0125), "d_L", "up")
    assert no_crossing.main.category == "N" and of_two_minds([0.1] * 12, b).main.category == "B"
    assert not any("too narrow" in x for curve in (no_crossing, of_two_minds([0.1] * 12, b)) for x in curve.sentences()), "no such interval, or six seeds"


NORMALISER, SHARE = "the hindsight bound in the normaliser", "profit as a share of the reference planner's without shift"
REASON = " there were {} pairs, against {} in the main analysis, so the pairs left out may be the reason."


@pytest.mark.parametrize("without, anchors, reruns", [(True, False, (NORMALISER,)), (False, True, (SHARE,)), (True, True, (NORMALISER, SHARE))])
def test_pairs_that_another_denominator_leaves_out_may_be_the_reason(without, anchors, reruns):
    """Place 4 (7.5, S5): 2/256 with eight pairs and 2/128 with seven."""
    d = simple([0.10] * 7 + [-0.05], bound=1.0, naive=[[-1.5 if anchors else 0.0]] + [[0.0]] * 7)
    if without:
        d.hindsight[0, 0] = NAN
    s = A.compare(d, 0.0125)
    assert (s.main.up.p, s.main.lead) == (2 / 256, "ahead")
    said = (f"This depends on the normaliser: with {A.join(reruns)}, the result is these policies not distinguished from the tuned heuristic."
            + "".join(f" With {x}" + REASON.format(7, 8) for x in reruns))
    assert s.flags() == s.flags(abstract=True) == [said]


def test_pairs_that_another_denominator_leaves_out_of_a_curve():
    ns = np.array([[0.10, 0.04]] * 9 + [[0.10, 0.13]])[..., None]
    d = data(ns, np.zeros_like(ns), x=(0.0, 1.0), bound=1.0)
    d.hindsight[0, 1] = NAN
    c = A.curve(d, A.compare(simple([0.1] * 12, bound=1.0), 0.0125), "d_L", "up")
    assert (c.main.falls[0].p, c.main.joint, c.reruns["NS_h"].n) == (2 / 1024, "declined", 9)
    said = f"This depends on the normaliser: with {NORMALISER}, the result is no change. With {NORMALISER}" + REASON.format(9, 10)
    assert c.flags() == c.flags(abstract=True) == [said]


# ------------------------------------------------------------------------------------------------------- H3 and H5
def test_what_follows_a_result_without_a_sentence_in_13_2():
    lost = A.compare(simple(cents(20, 21, 22, 23, 24, 25, 26), a="sft-small", b="sft-base", lost=[("sft-small", (6, 0, 0))]), 0.0125)
    assert A.standing("H5", {"C5.1": lost}) == "not supported: sft-base is not distinguished"
    assert A.after(lost) == ["With 6 pairs left, this test could not have rejected, whatever the differences were.",
                             ("This depends on how missing episodes are scored: with missing episodes scored at the arm's lowest result, the "
                              "result is sft-small ahead of sft-base. Episodes filled in: 1 (machine-lost 1).")]
    assert (lost.reruns["lowest"].up.p, lost.reruns["zero"].up.p) == (1 / 128, 2 / 128)
    six = A.compare(simple(cents(20, 21, 22, 23, 24, 25), a="sft-small", b="sft-base"), 0.0125)
    assert A.standing("H5", {"C5.1": six}) == "descriptive: with 6 pairs planned, its tests could not reject (section 1)"
    nine = A.compare(simple([0.1] * 9, a="pac-A", b="llm-A", names={"llm-A": "model-a"}), 0.0125)
    assert A.after(nine) == ["This depends on the summary statistic: with the interquartile mean, the result is pac-A not distinguished from model-a."]


def test_h3_is_judged_for_each_comparison():
    """12.2 (B1): section 1 has "Supported for a comparison"."""
    def found(first, second, **kw):
        return {name: A.compare(simple(d, a=a, b="llm-A", names={"llm-A": "model-a-1"}, **more), 0.0125)
                for name, a, d, more in (("C3.1", "llm-A-practice", first, {}), ("C3.2", "pac-A", second, kw))}
    up, down, flat = [0.1] * 8, [-0.1] * 8, [0.1, -0.1] * 4
    assert A.standing("H3", found(up, down)) == "C3.1 supported; C3.2 not supported: model-a-1 is ahead"
    assert A.standing("H3", found(up, up)) == "C3.1 supported; C3.2 supported"
    assert A.standing("H3", found(flat, up)) == "C3.1 not supported: model-a-1 is not distinguished; C3.2 supported"
    gone = found(up, up, lost=[("pac-A", (slice(None), 0, 0))])
    assert gone["C3.2"].main.n == 0 and A.standing("H3", gone) == "C3.1 supported; C3.2 not supported: no pair left"
    assert A.standing("H3", found(up[:6], up[:6])) == "descriptive: with 6 pairs planned, its tests could not reject (section 1)"
    assert A.standing("H3", found(up, down), cut="D-0009") == "descriptive (10.9, D-0009)"  # 12.5 (N2)


def test_a_family_without_a_comparison_has_no_result():
    for judged in (lambda: A.standing("H3", {}), lambda: A.standing("H5", {}), lambda: A.verdict([])):
        with pytest.raises(A.R.Refused, match="without a comparison"):
            judged()


def test_a_resample_leaves_out_a_pair_whose_drawn_seeds_are_all_missing():
    """7.3's bootstrap: such a pair has no score in that resample. Every score is 0.3, so every resample gives the same curve."""
    ns = np.full((4, 2, 10), 0.8)
    ns[:, 1] = 0.4
    d = data(ns, np.full((4, 2, 1), 0.5), x=(0.0, 1.0), lost=[("ppo", np.s_[0, :, 1:])])
    b = A.bootstrap(d)
    assert (b["lo"], b["hi"]) == (pytest.approx(0.75),) * 2 and b["beyond"] == 0


# ---------------------------------------------------------------------------------------------------- 6. sensitivity
@pytest.mark.parametrize("sigma, mde, power", [(0.05, 0.014072, 1.0), (0.10, 0.028144, 0.998787), (0.15, 0.042216, 0.841484),
                                               (0.20, 0.056288, 0.380959), (0.30, 0.084432, 0.0)])
def test_what_h2_can_detect(sigma, mde, power):
    assert A.detectable_h2(sigma) == (pytest.approx(mde, abs=1e-6), pytest.approx(power, abs=1e-6))


def test_the_dev_pairs_give_the_estimate():
    s = A.sensitivity([0.0] * 15 + [0.2] * 15, "H2")
    assert (s["sigma"], s["mde"], s["power"]) == (pytest.approx(0.1017095, abs=1e-7), pytest.approx(0.028625, abs=1e-6),
                                                  pytest.approx(0.998332, abs=1e-6))
    d = [0.0] * 9 + [0.2] * 9
    assert A.sensitivity(d, "H1", 24)["sigma"] == pytest.approx(0.1028992, abs=1e-7)
    assert A.sensitivity(d, "H1", 24)["mde"] == pytest.approx(0.058812, abs=1e-6)
    assert A.sensitivity(d, "H1", 12)["mde"] == pytest.approx(0.083172, abs=1e-6)
    assert A.sensitivity(d, "H1", 6)["mde"] is None


# ------------------------------------------------------------------------------------ the texts are the protocol's
def test_every_quoted_sentence_is_in_the_protocol():
    """Each template, cut at its fields, stands in 7.1, 7.2, 7.6, 8.3, 8.6 or 13.2. The one exception is «not run»: 8.6 has the
    family-directions that did not run named beside the summary, and gives no words for it. The rulings of D-0306 are not in the
    document yet. 5.4 gives the last words of its two sentences and no more."""
    text = " ".join((Path(A.__file__).resolve().parents[1] / "docs" / "RESEARCH_PROTOCOL.md").read_text().replace("`", "").split())
    if "the smallest difference of interest, in either direction" not in text:
        pytest.skip("docs/RESEARCH_PROTOCOL.md does not hold the words of D-0306 yet")
    assert A.NEITHER[1:].strip(".") in text and all(A.WORDS[name].endswith(A.NEITHER) for name in ("smaller", "of H4"))
    for name, template in A.WORDS.items():
        for part in re.split(r"\{\w+\}", template) if name not in ("not run", "smaller", "of H4") else ():
            assert part.strip(" .;,()") in text, name
