"""7.1's condition for an arm's own errors and 7.6's sentences on reruns, on constructed inputs. The expected answers are in section 10
of docs/review_responses/T3.7b-expected.md, counted in exact fractions before this code was changed for them."""
from dataclasses import replace

import numpy as np
import pytest
from arms import cents, data, simple, ten

from analysis import confirm as A

FOUR = np.arange(4)
LEVELS = (0.0, 1.0, 2.0)
C21 = A.compare(simple(cents(*range(10, 22))), 0.0125)  # supported, and by the interquartile mean too
MODEL = {"b": "llm-A", "names": {"llm-A": "model-a"}}
SCORED = "This depends on how missing episodes are scored: with "
ZERO, LOWEST = "missing episodes scored 0", "missing episodes scored at the arm's lowest result"


def near(p, exact, sigmas=4):
    """A p-value from 100,000 drawn vectors against the exact one."""
    return abs(p - exact) <= sigmas * (exact * (1 - exact) / 1e5) ** 0.5 + 1e-5


def both(study):
    return study.flags(), study.flags(abstract=True)


# ------------------------------------------------------------------------------------------------ 10.2, what rounding leaves
@pytest.mark.parametrize("n, least", [(12, 1 / 4096), (120, 1 / 100_001)])
def test_two_identical_arms_do_not_differ(n, least):
    g = np.random.default_rng(n)
    score, low, gap = g.normal(0.5, 0.3, n), g.normal(5e4, 1e4, (n, 1)), g.uniform(1e3, 3e4, (n, 1))
    s = A.compare(data(ten(score), score, naive=low, gap=gap), 0.0125)
    for name, o in (("main", s.main), *((h.name, o) for h, o in A.compared(s.reruns) if not h.profit)):
        p = 299 / 4096 if (n, name) == (12, "iqm") else least  # the middle six of twelve are all negative in 299 sign vectors
        assert (o.up.p, o.down.p, o.below.p, o.above.p) == (1, 1, p, p)
        assert o.lead == "neither" and o.equivalent == (p == least)
    assert A.span(s.main.ends) == "0.000 to 0.000" and s.main.estimate == 0
    flag = ("This depends on the summary statistic: with the interquartile mean, the result is these policies not distinguished from the tuned "
            "heuristic, and not practically equivalent.")
    assert both(s) == (([flag],) * 2 if n == 12 else ([], []))
    assert (s.reruns["raw"].up.p, s.reruns["share"].down.p) == (1, 1)


def test_the_bootstrap_of_two_identical_arms():
    g = np.random.default_rng(3)
    score, low, gap = g.normal(0.5, 0.3, (12, 3)), g.normal(5e4, 1e4, (12, 3)), g.uniform(1e3, 3e4, (12, 3))
    assert A.bootstrap(data(ten(score), score[..., None], naive=low, gap=gap, x=LEVELS)) == {"lo": 0, "hi": 0, "beyond": 0}


def test_a_difference_of_exactly_delta():
    m = A.compare(data(np.full((12, 10), 0.55), [0.5] * 12, naive=np.full((12, 1), 100.0), gap=np.full((12, 1), 130.0)), 0.0125).main
    assert (m.below.p, m.above.p, m.up.p, m.lead, m.equivalent) == (1, 1 / 4096, 1 / 4096, "ahead", False)


def test_the_tolerance_is_taken_from_the_values_tested():
    """7.2: 1e-12 of the mean of |d - shift|. Here the two values are 0.001 and -0.001 + 2e-14 off the shift: no tie."""
    assert A.p_values([0.051, 0.049 + 2e-14], 0.05) == (0.5, 0.75)


# ----------------------------------------------------------------------------------------------------- 10.3, the lowest NS
@pytest.mark.parametrize("why", ["crashed", "lost"])
def test_the_heuristic_loses_two_of_120_pairs_at_the_outermost_level(why):
    """The case of prof-stats in the first review round (event 2954)."""
    ppo, other = np.tile([0.60, 0.58, 0.55, 0.53], (120, 1)), np.full((120, 4), 0.5)
    ppo[5, 3], other[5, 3] = -1.47, -1.5
    c = A.curve(data(ten(ppo), other[..., None], x=(0, 1, 2, 3), **{why: [("heuristic", ([40, 90], 3, 0))]}), C21, "s_D", "up")
    m = c.main
    assert m.n == 118 and {t.p for t in (*m.falls, *m.under)} == {1 / 100_001}
    if why == "lost":
        assert m.supported and m.joint == "declined" and m.falls[0].own == {}
        return
    assert all(near(t.own["heuristic"], 0.006594) for t in m.falls) and all(near(t.own["heuristic"], 0.750) for t in m.under)
    assert m.joint == "none" and not m.supported


def curve4(**kw):
    """Curve 4 of section 5 (test_confirm.py has the others)."""
    from test_confirm import CURVES, curve_data
    return curve_data(*CURVES[4], **kw)


def test_the_lowest_result_may_stand_on_a_pair_that_is_out():
    d = curve4(crashed=[("heuristic", (0, 3, 0))])
    for profit in d.profit.values():
        profit[5, 3] -= 2 * d.oracle[5, 3]
    d.oracle[5, 1] = d.naive[5, 1]
    m = A.curve(d, C21, "s_D", "up").main
    assert m.n == 10 and {t.p for t in (*m.falls, *m.under)} == {1 / 1024}
    assert {t.own["heuristic"] for t in (*m.falls, *m.under)} == {1025 / 2048} and m.joint == "none" and not m.supported


def test_a_pair_that_is_out_for_another_reason_stays_out():
    from test_confirm import MEANS
    d = data(ten(MEANS, (7, 0.10)), [0.5] * 8, crashed=[("ppo", (3, 0, 9))])
    d.oracle[3] = np.nan
    m = A.compare(d, 0.0125).main
    assert (m.n, m.up.p, m.up.own, m.above.own) == (7, 2 / 128, {}, {})


def test_an_arm_without_a_completed_episode_at_one_level():
    d = data(ten(np.full((12, 3), 0.6)), np.full((12, 3, 1), 0.5), x=LEVELS, crashed=[("ppo", np.s_[:, 2, :])])
    c = A.curve(d, C21, "s_b", "up")
    assert c.main.n == 0 and c.reruns == {} and c.sentences() == ["No pair of elasticity moved up was left, so there is no result and no category."]


# ----------------------------------------------------------------------------------------------- 10.4, a slope, each arm in turn
def three(d, *, ppo=(), other=(), **kw):
    """The policies ahead of the heuristic, which is at 0.5, by d at the three levels. ppo and other: (place, NS) of a lowest result; the
    other arm keeps its difference there."""
    base = np.full(np.shape(d), 0.5)
    for at, low in other:
        base[at] = low
    return A.curve(data(ten(base + np.array(d), *ppo), base[..., None], x=LEVELS, **kw), C21, "s_b", "up")


DOWN = [(0.10, 0.07, 0.04)]
LOST = "On the episodes completed, the advantage was established to decline as elasticity moved up, measured {}. This was no longer established once {}, so we do not make the claim."
OWN_SCALE, SAME_GAP = "against each level's own reference gap", "against the same pairs' gap without shift"
TWO = f"both {OWN_SCALE} and {SAME_GAP}"
OUTER = "at the outermost level against its own reference gap"
PPO = "the {} that the trained policy lost to its own errors {} scored at its lowest result"
HEUR = "the {} that the tuned heuristic lost to its own errors {} scored at its lowest result"


# twelve pairs of one size: the interquartile mean's test gives 299/4096 there, and the main analysis 1/4096
IQM_LAST = "This depends on the summary statistic: with the interquartile mean, the result is neither arm ahead at the outermost level."


def own_ps(tests):
    return [{arm: p for arm, p in t.own.items()} for t in tests]


def test_a_decline_that_the_policies_own_errors_take_back():
    """(a): seed 100 is lost at level 0 on four pairs, where its lowest NS is -2.0."""
    c = three(DOWN * 12, ppo=[((11, 0), -2.0)], crashed=[("ppo", (FOUR, 0, 0))])
    m = c.main
    assert [t.p for t in m.falls] == [1 / 4096] * 2 and own_ps(m.falls) == [{"ppo": 3135 / 4096}] * 2
    assert m.joint == "none" and not m.supported
    assert (c.flags(), c.flags(abstract=True)) == ([IQM_LAST], [])
    assert LOST.format(TWO, PPO.format("4 episodes", "were")) in c.sentences() and LOST.format(TWO, PPO.format("4 episodes", "were")) in c.sentences(abstract=True)
    assert A.tests_made([c]) == 8 + 5


def test_the_same_losses_at_the_outermost_level():
    """(b): they make the slope steeper, and take back that the policy is ahead there."""
    c = three(DOWN * 12, ppo=[((11, 2), -2.0)], crashed=[("ppo", (FOUR, 2, 0))])
    m = c.main
    assert own_ps(m.falls) == [{"ppo": 1 / 4096}] * 2 and m.joint == "declined" and m.supported
    assert (m.above.p, m.above.own["ppo"], m.last) == (1 / 4096, 3693 / 4096, None)
    said = ("On the episodes it completed, the test favoured the trained policy. It no longer did once the 4 episodes that the trained policy lost to "
            f"its own errors were scored at its lowest result (-0.045 {OUTER}, 99.4% interval -0.214 to 0.040), so we do not make the claim.")
    assert said in c.sentences() and not any("completed" in s for s in c.sentences(abstract=True))


def test_one_of_two_arms_is_enough_to_take_a_slope_back():
    """(c), and (e) of event 3011: both arms' episodes together would have given the decline back."""
    c = three([(0.06, 0.03, 0.0)] * 16, ppo=[((1, 0), -0.64)], other=[((2, 0), 0.36)],
              crashed=[("ppo", (0, 0, 0)), ("heuristic", (np.arange(9, 16), 0, 0))])
    m = c.main
    assert m.n == 9 and [t.p for t in m.falls] == [1 / 512] * 2 and own_ps(m.falls) == [{"ppo": 10 / 512, "heuristic": 1 / 65536}] * 2
    assert m.joint == "none" and LOST.format(TWO, PPO.format("one episode", "was")) in c.sentences()
    assert [c.reruns[h].falls[0].p for h in ("lowest", "zero")] == [10 / 65536, 1 / 65536]
    assert c.reruns["lowest"].joint == c.reruns["zero"].joint == "none" and c.flags() == c.flags(abstract=True) == []


@pytest.mark.parametrize("also, own, back", [([], 12, True), ([("heuristic", (13, 2, 0))], 13, False), ([("heuristic", (14, 0, 0))], 12, True)],
                         ids=["one arm", "both arms", "the other arm on a pair that is out"])
def test_what_one_arm_lost_cannot_cancel(also, own, back):
    """12.3 (M1): the slope that the main analysis lost comes back in the reruns that fill in, in the text alone. The bar needs an episode of each arm."""
    c = with_one_out([(0.04, 0.01, -0.02)] * 14, heuristic=(2, 0.5), ppo=(0, -0.66), crashed=[("ppo", (0, 0, 0))], lost=[("ppo", np.s_[11:14, 2, :]), *also])
    m, r = c.main, {h: c.reruns[h].falls[0] for h in ("iqm", "zero", "lowest", "ten")}
    assert m.n == 11 and [t.p for t in m.falls] == [1 / 2048] * 2 and own_ps(m.falls) == [{"ppo": 12 / 2048}] * 2 and m.joint == "none"
    assert LOST.format(TWO, PPO.format("one episode", "was")) in c.sentences()
    assert {h: (t.p, t.own) for h, t in r.items()} == {"iqm": (67 / 2048, {"ppo": 67 / 2048}), "zero": (1 / 16384, {"ppo": own / 16384}),
                                                       "lowest": (15 / 16384, {}), "ten": (1 / 1024, {"ppo": 12 / 2048})}
    assert c.reruns["zero"].joint == c.reruns["lowest"].joint == ("declined" if back else "none")
    assert c.flags() == [("This depends on the summary statistic and how missing episodes are scored: with the interquartile mean, the result is neither "
                          f"arm ahead at the outermost level; with {ZERO} and {LOWEST}, the result is a decline and H4b supported (section 1, condition 2). "
                          "Episodes filled in: 31 (machine-lost 30, programming-error 1).") if back else IQM_LAST]
    assert c.flags(abstract=True) == []


def test_both_arms_take_a_slope_back():
    c = three(DOWN * 12, ppo=[((11, 0), -2.0)], other=[((10, 2), -1.5)], crashed=[("ppo", (FOUR, 0, 0)), ("heuristic", (11, 2, 0))])
    assert c.main.n == 11 and [t.p for t in c.main.falls] == [1 / 2048] * 2
    assert own_ps(c.main.falls) == [{"ppo": 1659 / 2048, "heuristic": 2049 / 4096}] * 2
    once = PPO.format("4 episodes", "were") + ", nor, taken separately, once " + HEUR.format("one episode", "was")
    assert LOST.format(TWO, once) in c.sentences()


def test_the_two_scales_fail_for_different_arms():
    """(e) of event 2981."""
    gap = np.ones((14, 3))
    gap[:6, 2], gap[12:, 2] = 0.25, 4
    c = three(DOWN * 14, ppo=[((6, 0), -0.2)], other=[((7, 2), 0.46)], gap=gap, crashed=[("ppo", (np.arange(6), 0, 0)), ("heuristic", ([12, 13], 2, 0))])
    m, s = c.main, c.sentences()
    assert m.n == 12 and [t.p for t in m.falls] == [1 / 4096] * 2
    assert own_ps(m.falls) == [{"ppo": 331 / 4096, "heuristic": 1 / 16384}, {"ppo": 1 / 4096, "heuristic": 2221 / 16384}]
    assert LOST.format(OWN_SCALE, PPO.format("6 episodes", "were")) in s and LOST.format(SAME_GAP, HEUR.format("2 episodes", "were")) in s
    assert own_ps(m.under) == [{"heuristic": 3109 / 16384}, {"heuristic": 12245 / 16384}]
    assert any(f"(0.046 {OUTER}, 99.4% interval 0.040 to 0.060; 0.067 at the outermost level against the gap without shift, 99.4% interval 0.010 to 0.172), "
               "so we" in x for x in s)


# ------------------------------------------------------------------------------------ 10.7, a rerun under the same condition (B1)
def test_a_rerun_is_worked_out_after_the_same_condition():
    """B1 (a), with gaps that differ, so that each scale has its own lost profit."""
    D, H = np.array([1.0] * 4 + [2] * 7 + [3]), np.array([1.25] * 4 + [4] * 7 + [6])
    s = A.compare(data(ten([0.6] * 12, (11, -2.0)), [0.5] * 12, gap=D[:, None], naive=np.full((12, 1), 10.0), bound=(H / D)[:, None],
                       crashed=[("ppo", (FOUR, 0, 0))]), 0.0125)
    got = {h.name: (o.up.p, *o.up.own.values()) for h, o in A.compared(s.reruns)}
    assert (s.main.up.p, s.main.up.own) == (1 / 4096, {"ppo": 1494 / 4096}) and s.main.lead == "neither"
    assert got == {"NS_h": (1 / 4096, 2739 / 4096), "raw": (1 / 4096, 251 / 4096), "share": (1 / 4096, 300 / 4096), "iqm": (299 / 4096, 794 / 4096),
                   "world": (1 / 4096, 626 / 4096), "zero": (1 / 4096, 1494 / 4096), "lowest": (1494 / 4096,), "ten": (1 / 256, 1494 / 4096)}
    assert both(s) == ([], []) and len(s.taken_back()) == 1 and "4 episodes" in s.taken_back()[0]


def test_only_the_interquartile_mean_is_named_and_the_second_seed_is_under_the_condition_too():
    """B1 (b) and (d) of event 3010."""
    s = A.compare(data(ten([0.6] * 24, (23, -2.0)), [0.5] * 24, crashed=[("ppo", (np.arange(6), 0, 0))], **MODEL), 0.025)
    assert near(s.main.up.own["ppo"], 0.081035) and near(s.second.up.own["ppo"], 0.081035)
    assert near(s.reruns["iqm"].up.p, 0.011328) and near(s.reruns["iqm"].up.own["ppo"], 0.011328)
    assert both(s) == (["This depends on the summary statistic: with the interquartile mean, the result is these policies ahead of model-a."],) * 2


def test_a_lead_that_filling_in_gives_stays_in_the_results():
    """B1 (c): the model that it speaks against lost nothing."""
    model, rows = np.full(24, 0.1), [("crashed", 19, 22), ("lost", 22, 24)]
    model[22:] = -0.15
    s = A.compare(data(ten([0.2] * 24, (0, -0.15)), model, **{why: [("ppo", np.s_[i:j, 0, :])] for why, i, j in rows}, **MODEL), 0.025)
    assert s.main.n == 19 and near(s.main.up.own["ppo"], 0.034511) and s.main.lead == "neither"
    assert near(s.reruns["zero"].up.p, 0.000110) and near(s.reruns["zero"].up.own["ppo"], 0.014605) and near(s.reruns["lowest"].up.p, 0.034511)
    assert s.flags() == [("This depends on the summary statistic and how missing episodes are scored: with the interquartile mean and missing episodes "
                         "scored 0, the result is these policies ahead of model-a. Episodes filled in: 50 (machine-lost 20, programming-error 30).")]
    assert s.flags(abstract=True) == ["This depends on the summary statistic: with the interquartile mean, the result is these policies ahead of model-a."]


GONE = np.s_[-1:]  # one pair more, without a gap at level 1: it is out, and its episodes at the other levels count for the lowest NS


def with_one_out(d, *, heuristic, ppo, **kw):
    """d, and a last pair that is out. heuristic and ppo: (level, NS) of the lowest result, which stands on that pair."""
    n = len(d)
    base, lead = np.full((n + 1, 3), 0.5), np.vstack([d, [[0.4, 0.4, 0.4]]])
    ns = ten(base + lead)
    base[n, heuristic[0]], ns[n, ppo[0], 0] = heuristic[1], ppo[1]
    gap = np.ones((n + 1, 3))
    gap[n, 1] = 0
    return A.curve(data(ns, base[..., None], x=LEVELS, gap=gap, **kw), C21, "s_b", "up")


@pytest.mark.parametrize("harmless", [False, True])
def test_a_decline_that_the_heuristics_own_episodes_give(harmless):
    """(f) of events 3010 and 3011: with one harmless loss of ppo too, one of the two arms is enough."""
    last = 0.040 - 0.001 * np.arange(16)
    first = last + np.array([0.06] * 8 + [-0.02] * 4 + [0] * 4)
    first[12:] = 0.10
    d = np.stack([first, (first + last) / 2, last], 1)
    c = with_one_out(d, heuristic=(0, 0.36), ppo=(0, 0.5), crashed=[("heuristic", (np.arange(12, 16), 0, 0)), *([("ppo", (0, 0, 0))] if harmless else [])])
    assert c.main.n == 12 and [t.p for t in c.main.falls] == [56 / 4096] * 2 and c.main.joint == "none"
    assert [c.reruns[h].falls[0].p for h in ("lowest", "zero")] == [56 / 65536, (102 if harmless else 56) / 65536]
    said = f"{SCORED}{ZERO} and {LOWEST}, the result is a decline and H4b supported (section 1, condition 2)."
    n = 5 if harmless else 4
    assert c.flags() == [f"{said} Episodes filled in: {n} (programming-error {n})."] and c.flags(abstract=True) == [said]


def test_a_decline_that_needs_both_arms_episodes_stays_in_the_results():
    """(g) of event 3011."""
    d = [(0.06, 0.03, 0.0)] * 9 + [(0.0, 0.03, 0.06)] + [(0.06, 0.03, 0.0)] * 2
    c = with_one_out(d, heuristic=(0, 0.30), ppo=(2, 0.30), crashed=[("heuristic", (10, 0, 0)), ("ppo", (11, 2, slice(None)))])
    assert c.main.n == 10 and [t.p for t in c.main.falls] == [11 / 1024] * 2 and own_ps(c.main.falls) == [{"ppo": 11 / 2048, "heuristic": 11 / 2048}] * 2
    assert c.reruns["lowest"].falls[0].p == 11 / 4096
    assert c.flags() == [f"{SCORED}{ZERO} and {LOWEST}, the result is a decline and H4b supported (section 1, condition 2). Episodes filled in: 11 (programming-error 11)."]
    assert c.flags(abstract=True) == []


def test_a_lead_that_the_other_arms_own_errors_give_stands_in_the_abstract():
    """(h)."""
    ppo, other = ten([-1.9] + [0.6] * 23, (0, -2.0)), np.array([-2.0] + [0.5] * 23)
    s = A.compare(data(ppo, other, crashed=[("ppo", (12, 0, slice(None))), ("heuristic", (np.arange(13, 24), 0, 0))]), 0.0125)
    assert (s.main.n, s.main.up.p, s.main.up.own) == (12, 1 / 4096, {"ppo": 4097 / 8192}) and s.main.lead == "neither"
    assert near(s.reruns["lowest"].up.p, 0.000244) and near(s.reruns["zero"].up.p, 0.000095) and near(s.reruns["zero"].up.own["ppo"], 0.049088)
    said = f"{SCORED}{LOWEST}, the result is these policies ahead of the tuned heuristic."
    assert both(s) == ([said + " Episodes filled in: 21 (programming-error 21)."], [said])


# ------------------------------------------------------------------------------- events 2962, 2981 and 2982: the two places
def test_a_lead_from_episodes_that_were_not_run():
    s = A.compare(data(ten([0.6] * 5 + [0.3, 0.7] * 9 + [0.3]), [0.5] * 24, unplayed=[("llm-A", (np.arange(5, 24), 0, 0))], **MODEL), 0.025)
    assert s.main.n == 5 and s.reruns["zero"].lead == "ahead" and near(s.reruns["lowest"].up.p, 0.412903)
    assert both(s) == ([f"{SCORED}{ZERO}, the result is these policies ahead of model-a. Episodes filled in: 19 (not-run 19)."], [])


def ten_pairs_lost(scores, other):
    """14 pairs with these scores of ppo, and ten more on which it loses all ten seeds, nine to its own errors."""
    ns = ten([*scores, *[0.5] * 10])
    return A.compare(data(ns, [other] * 24, crashed=[("ppo", np.s_[14:23, 0, :])], lost=[("ppo", np.s_[23, 0, :])]), 0.0125)


def test_a_lead_of_the_other_arm_that_the_policies_own_errors_give():
    s = ten_pairs_lost([0.6, 0.4] * 7, 0.5)
    assert near(s.reruns["zero"].down.p, 0.000654) and near(s.reruns["lowest"].down.p, 0.0320)
    said = f"{SCORED}{ZERO}, the result is the tuned heuristic ahead of these policies."
    assert both(s) == ([said + " Episodes filled in: 100 (machine-lost 10, programming-error 90)."], [said])


def test_a_lead_that_needs_the_episode_lost_to_a_machine():
    s = ten_pairs_lost([0.0] * 8 + [0.2] * 6, 0.1)
    assert all(near(s.reruns[h].down.p, 0.011328) for h in ("zero", "lowest"))
    assert s.flags() == [(f"{SCORED}{ZERO} and {LOWEST}, the result is the tuned heuristic ahead of these policies. Episodes filled in: 100 "
                          "(machine-lost 10, programming-error 90).")]
    assert s.flags(abstract=True) == []


def test_a_lead_that_filling_in_takes_away():
    ns = ten([0.20 + 0.01 * i for i in range(14)] + [0.5] * 10)
    s = A.compare(data(ns, [0.15] * 24, lost=[("ppo", np.s_[14:, 0, :])]), 0.0125)
    assert s.main.up.p == 1 / 2**14 and s.reruns["zero"].lead == "neither" and s.reruns["lowest"].lead == "ahead"
    assert both(s) == ([f"{SCORED}{ZERO}, the result is these policies not distinguished from the tuned heuristic."],) * 2


SHORT = f"{SCORED}{ZERO}, which fills in {{}} episodes, {{}} no longer established. The results say what that rerun gives instead."


@pytest.mark.parametrize("at, own, gives, causes, abstract", [
    (0.5, 0, "ahead of model-a", "not-run 17", None), (0.04, 0, "not distinguished from model-a, and practically equivalent", "not-run 17", None),
    (0.5, 16, "ahead of model-a", "not-run 1, programming-error 16", "ahead of model-a"), (0.12, 0, "not distinguished from model-a", None, "not distinguished from model-a")])
def test_a_models_lead_that_another_yes_replaces(at, own, gives, causes, abstract):
    """Event 2981, (a) to (d): the abstract does not name a yes that stays in the results, and says that the lead falls."""
    crashed, unplayed = np.arange(7, 7 + own), np.arange(7 + own, 24)
    s = A.compare(data(ten([0.5] * 7 + [at] * 17), [0.60 + 0.01 * i for i in range(7)] + [0.6] * 17, crashed=[("llm-A", (crashed, 0, 0))],
                       unplayed=[("llm-A", (unplayed, 0, 0))], **MODEL), 0.025)
    assert s.main.n == 7 and s.main.down.p == 1 / 128 and s.main.lead == "behind"
    full = f"{SCORED}{ZERO}, the result is these policies "
    assert s.flags() == [f"{full}{gives}." + (f" Episodes filled in: 17 ({causes})." if causes else "")]
    assert s.flags(abstract=True) == ([f"{full}{abstract}."] if abstract else [SHORT.format(17, "the lead of model-a over these policies is")])


def test_a_lead_at_the_outermost_level_never_stands_in_the_abstract():
    d = np.repeat([[0.10 + 0.005 * i] for i in range(12)] + [[0.10]] * 3, 3, 1)
    c = three(d, lost=[("ppo", np.s_[12:, 2, :])])
    assert c.main.above.p == 1 / 4096 and c.main.last == "above" and near(c.reruns["zero"].above.p, 0.485901)
    assert (c.flags(), c.flags(abstract=True)) == ([f"{SCORED}{ZERO}, the result is neither arm ahead at the outermost level."], [])


@pytest.mark.parametrize("more, why, gives, abstract", [
    (5, "lost", "no change and H4b not supported (section 1, condition 2).", None),
    (12, "unplayed", "a rise and H4b not supported (section 1, condition 2). Episodes filled in: 120 (not-run 120).", (120, "the decline and H4b are"))])
def test_a_decline_that_filling_in_takes_away(more, why, gives, abstract):
    d = [(0.10 + 0.002 * i, 0.07, 0.04 - 0.001 * i) for i in range(12)] + DOWN * more
    c = three(d, **{why: [("ppo", np.s_[12:, 0, :])]})
    assert c.main.joint == "declined" and c.main.supported and c.reruns["lowest"].supported
    full = f"{SCORED}{ZERO}, the result is {gives}"
    assert c.flags() == [full] and c.flags(abstract=True) == [SHORT.format(*abstract) if abstract else full]


def test_a_decline_that_moves_to_the_other_scale():
    from test_confirm import curve
    c = curve(1)
    assert c.main.changes == ("declined", "none")
    other = replace(c.main, falls=c.main.falls[::-1], rises=c.main.rises[::-1])
    assert [p.words for p in c.parts(A.RERUNS[0], other)] == ["a change on one scale only, a decline against the gap without shift"]
    c.reruns = {"NS_h": other}
    assert c.flags(abstract=True) == [("This depends on the normaliser: with the hindsight bound in the normaliser, the result is a change on one scale "
                                      "only, a decline against the gap without shift.")]


# -------------------------------------------------------------------------------------------------------- 10.10, the count
def test_the_count_of_tests():
    from test_confirm import own_error
    assert A.tests_made([own_error(0.10)]) == 4 + 2 and A.tests_made([A.compare(simple([0.1] * 8), 0.0125)]) == 4
    assert A.tests_made([A.compare(simple([np.nan]), 0.0125)]) == 0
