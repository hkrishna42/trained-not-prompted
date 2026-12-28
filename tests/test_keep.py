"""Protocol 4.2's keep rule as one function that every tuning loop calls (T3.3e; the loops are those of T3.3a, T3.6, T4.4 and T4.6a).
Written before the code, from 4.2, 5.1, 5.4 and 9.5 as the supplement to T2.9b leaves them. The rows are made by hand and measure nothing.

THE INTERFACE, analysis/keep.py. No more is fixed than the tests ask.

judge(attempt, kept, *, naive, oracle, hindsight, pairs, c) -> dict
  attempt, kept   the rows of episodes.jsonl (5.1) of the attempt and of the version kept so far: lists of dicts, in any order. kept is
                  None for attempt 0 and, in 9.8, for the first version that could be scored
  naive, oracle, hindsight
                  the rows of these arms on the same pairs, from one run or several. NS and D come from the first two, NS_h from
                  hindsight_bound (5.4). A pair whose bound is not above naive's profit has no NS_h (S5)
  pairs           the evaluator's pairs, a list of (world_id, eval_seed)
  c               the threshold, in a form that 4.2's table has for the arm of these rows. It has no default:
                    0              the prompts, llm-* (9.5)
                    "paired"       2 sd(d_e) / sqrt(n), n the number of pairs: heuristic, pto, pac-A and pac-B
                    (x, y, z)      2 sqrt(sd(d_e)^2 / n + 2 v), v the sample variance of these three dev scores, of ppo's three pilot
                                   seeds. A loop reads them from the files of its runs and writes the run IDs beside c. No other arm has
                                   this form: a classical arm whose fitting is random "has no further term", since what is frozen is the fit
                                   that was scored (4.2; D-0484, D-0509)
  It returns a dict that json.dumps writes, with at least these keys:
    m             m_i, the mean of the d_e
    c             the threshold, a number
    mean_e        the mean of the e_e
    kept          the verdict, True or False
    refused_by    the conditions of 4.2 that refuse the attempt, in its order: "c", "tail", both, or none if it is kept
    undefined     the pairs on which NS is undefined, each as [world_id, eval_seed]. They enter none of m, c and mean_e
    stops         what asks for an audit, in this order. "above the bound": on some pair, with or without an NS_h, the attempt earned more
                  than the hindsight bound, a validity failure (4.5), by the one rule there is for it, analysis.confirm.above (D-0345).
                  Then 4.2's signs of an implausible score: "score above 1", "gain above 0.25" and "NS_h above 0.95". They are for
                  the loop to act on, and change nothing in the verdict
  With kept=None there is nothing to compare: m, c and mean_e are None, kept is True, and the stops that need no kept version are looked
  for all the same.
  It raises ValueError where it would have to guess, and the message says what is wrong by its pair (the world_id), arm, run, field or
  argument: rows of any of the five that are not on exactly the evaluator's pairs, each once; an attempt or a kept version with rows of two
  runs, training seeds or arms, or the two of different arms or training seeds, or of ppo with another seed than 0 (4.3); rows of another arm
  than naive, oracle or hindsight names; a pair whose world file was not the same for all; a value it reads that is null, NaN or infinite:
  profit of all but hindsight, profit_before_tail of the attempt and the kept version only, and hindsight_bound; a bound below naive's
  profit, by the same rule as above; an arm without a row in 4.2's table, or a c in another form than its row has, three scores of which
  one is not finite among them; no pair with D above 0, or a single one with "paired" or the scores.

crashed_out(reasons) -> bool
  reasons         one entry for each attempt so far, in order: None if it was scored, else why it crashed. What makes two reasons the
                  same is the loop's to say (9.8 does for pac); here they are the same if they are equal
  True if the last three attempts crashed for the same reason.

THE GUARD of 9.5, which holds the final prompt against attempt 0, is another function, and no caller takes judge() for it. It asks for a gain
above 0 and for nothing else: it does not use the second condition (4.2), it has no stop on NS_h, and its pairs have no runs of hindsight.

THREE READINGS, which prof-rl has confirmed with the points on the bound, the arm's row, the seeds and the guard (event 3972). On a pair with D
at or below 0, where 5.4 leaves NS undefined, n is the number of pairs left and not 30, as 4.7 has it for the same formula. The stop on NS_h
is looked for there too. And a row of naive, oracle or hindsight that is missing is refused, not passed over."""
import json
import math
import random
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PAIRS = [(f"dev-{w}", seed) for w in "123456" for seed in range(1000, 1005)]  # 4.2: 6 dev worlds, seeds 1000 to 1004
TINY = 2 ** -20
SCORES = (0.40, 0.42, 0.47)
MILLION = 10**6
FIELDS = {"campaign": None, "declared_worlds": "dev", "world_family": "dev", "base_world_id": None, "shift_family": None, "shift_level": None,
          "variant": None, "privileged": False, "days_run": 180, "pricing_regime": "free"}


def judge(*args, **kw):
    """Imported here, so that before the code exists each test fails and the file still collects."""
    from analysis.keep import judge
    return judge(*args, **kw)


def rows(arm, profits, before=None, bounds=None, run="R-1", pairs=PAIRS, train_seed=None):
    """An arm's rows of episodes.jsonl on these pairs, with the fields of 5.1 that say which episode it is and what it earned."""
    before, bounds = before or [0.0] * len(pairs), bounds or [None] * len(pairs)
    return [FIELDS | {"arm": arm, "run_id": run, "world_id": w, "eval_seed": s, "train_seed": train_seed, "world_sha256": f"sha of {w}",
                      "profit": p, "profit_before_tail": b, "hindsight_bound": h} for (w, s), p, b, h in zip(pairs, profits, before, bounds, strict=True)]


def case(d, e=TINY, *, ns=0.25, D=(512, 1024, 2048), bound=8, pairs=None, arm="heuristic"):
    """What judge() gets for these paired differences: d_e in NS, e_e before the tail, and the kept version's NS, one for each pair or one
    for all. D goes round. The bound lies `bound` times D above naive's profit, far enough for NS_h to be small. Every number is a sum of
    powers of two unless the test's own is not, so a value on a limit is on it exactly."""
    pairs = pairs or PAIRS[:len(d)]
    n, train_seed = len(pairs), 0 if arm == "ppo" else None
    D = [D[i % len(D)] for i in range(n)]
    e, ns = ([x] * n if isinstance(x, (int, float)) else x for x in (e, ns))
    low = [64 * i - 256 for i in range(n)]  # naive's profit, of either sign
    old = [x + y * g for x, y, g in zip(low, ns, D, strict=True)]
    return {"attempt": rows(arm, [x + y * g for x, y, g in zip(old, d, D, strict=True)], [32 + y * g for y, g in zip(e, D, strict=True)], run="R-2",
                            pairs=pairs, train_seed=train_seed),
            "kept": rows(arm, old, [32.0] * n, pairs=pairs, train_seed=train_seed),
            "naive": rows("naive", low, pairs=pairs), "oracle": rows("oracle", [x + g for x, g in zip(low, D, strict=True)], pairs=pairs),
            "hindsight": rows("hindsight", [x + 2 * g for x, g in zip(low, D, strict=True)], bounds=[x + bound * g for x, g in zip(low, D, strict=True)],
                              pairs=pairs),
            "pairs": pairs, "c": "paired"}


def third(**profits):
    """The evaluator's 30 pairs with these profits on the third, (dev-1, 1002): of any of the five arms, and the bound."""
    x = case([0.0625] * 30)
    for name, value in profits.items():
        row, field = (x["hindsight"], "hindsight_bound") if name == "bound" else (x[name], "profit")
        row[2][field] = value
    return x


def verdict(x):
    out = judge(**x)
    return out["kept"], out["refused_by"]


def around(mean, by, n=30):
    """n differences, half of them `by` above this mean and half below. Their squares about it add up to n by^2."""
    return [mean + by, mean - by] * (n // 2)


# ------------------------------------------------------------------ the threshold
@pytest.mark.parametrize("mean, kept", [(0.1, True), (0.01858, True), (0.01856, False), (0.0184, False), (-0.1, False)])
def test_the_threshold_of_a_paired_comparison(mean, kept):
    """4.2: "`heuristic`, `pto`, `pac` | `2 · sd(d_e) / √30`, from the attempt's own 30 paired differences", kept "if and only if `m_i > c`"
    and the second condition holds, and "Every standard deviation divides by `n - 1`". By hand: sd = 0.05 sqrt(30/29), so
    c = 2 · 0.05 / sqrt(29) = 0.018570. Divided by n it would be 0.018257, and 0.0184 would be kept."""
    out = judge(**case(around(mean, 0.05)))
    assert (out["m"], out["c"]) == (pytest.approx(mean), pytest.approx(0.1 / math.sqrt(29)))
    assert (out["kept"], out["refused_by"]) == (kept, [] if kept else ["c"])


@pytest.mark.parametrize("mean, kept", [(0.1037, True), (0.1036, False), (0.095, False), (0.0186, False)])
def test_the_threshold_with_the_noise_of_training(mean, kept):
    """4.2: "`2 · sqrt( sd(d_e)² / 30 + 2 σ̂²_train )`, where `σ̂²_train` is the sample variance of the three pilot seeds' dev scores". By
    hand: the scores lie -0.03, -0.01 and 0.04 from their mean, so
    their variance is 0.0026 / 2, and c = 2 sqrt(0.0025/29 + 0.0026) = 0.103657. With the variance over 3 it would be 0.0853, and with it
    counted once 0.0745."""
    out = judge(**case(around(mean, 0.05), arm="ppo") | {"c": SCORES})
    assert (out["m"], out["c"]) == (pytest.approx(mean), pytest.approx(2 * math.sqrt(0.0025 / 29 + 0.0026)))
    assert (out["kept"], out["refused_by"]) == (kept, [] if kept else ["c"])


@pytest.mark.parametrize("d, kept", [((0.5, -0.25), True), ((0.5, -0.5 + TINY), True), ((0.5, -0.5), False), ((0.25, -0.5), False),
                                     ((TINY,), True), ((0.0,), False)])
def test_a_prompt_is_kept_on_any_gain(d, kept):
    """4.2: "`llm-*` prompts | 0"; 9.5: "an attempt is kept if its mean paired improvement over the kept prompt … is positive and the second
    condition of 4.2 holds". The evaluator has two episodes, or one after 9.6's cut."""
    out = judge(**case(d, arm="llm-A") | {"c": 0})
    assert (out["m"], out["c"], out["kept"], out["refused_by"]) == (sum(d) / len(d), 0, kept, [] if kept else ["c"])


@pytest.mark.parametrize("d, kept", [(around(1 / 32, 1 / 64, 2), False), (around(1 / 32 + TINY, 1 / 64, 2), True), ([0.0] * 30, False), ([TINY] * 30, True)],
                         ids=["on the threshold", "above it", "nothing changed", "the same gain everywhere"])
def test_a_gain_that_only_reaches_the_threshold_is_not_kept(d, kept):
    """4.2: "if and only if `m_i > c`". Two differences 1/64 from their mean have sd = sqrt(2)/64, so 2 sd / sqrt(2) is 1/32. Thirty that are
    all equal have c = 0."""
    assert verdict(case(d)) == (kept, [] if kept else ["c"])


# ------------------------------------------------------------------ the second condition
@pytest.mark.parametrize("d, e, refused_by", [
    (0.125, TINY, []), (0.125, 0.0, ["tail"]), (0.125, -TINY, ["tail"]), (0.125, around(0, 0.25), ["tail"]), (0.125, around(TINY, 0.25), []),
    (-0.125, 0.5, ["c"]), (-0.125, 0.0, ["c", "tail"]), (0.0, -0.5, ["c", "tail"])])
@pytest.mark.parametrize("arm, c", [("heuristic", "paired"), ("pto", "paired"), ("pac-A", "paired"), ("ppo", (0.5, 0.5, 0.5)), ("llm-A", 0)])
def test_an_attempt_must_also_gain_before_the_tail(d, e, refused_by, arm, c):
    """4.2: "Attempt `i` is kept only if `m_i > c` and the mean of the `e_e` is above 0. This holds for every arm of the table, the prompts of
    9.5 included." The budgets table gives "the number of attempts that only this second condition refused", so each condition is named.
    An end-game inside the tail adds exactly nothing before it."""
    out = judge(**case([d] * 30, e, arm=arm) | {"c": c})
    assert out["mean_e"] == (e if isinstance(e, float) else sum(e) / 30)
    assert (out["kept"], out["refused_by"]) == (not refused_by, refused_by)


def test_every_difference_is_divided_by_its_own_pairs_gap():
    """Section 0: `NS` is "`(J(a,w,s) - J(naive,w,s)) / D(w,s)`"; 4.2: the `e_e` are "divided by the same pair's `D`". On the first pair the
    attempt earns 512 more, before the tail 512 less; on the second 64 less and 128 more. In money it gains in all and loses before the
    tail. By hand, with D of 4096 and 256: m = (0.125 - 0.25) / 2 and the mean of the e_e = (-0.125 + 0.5) / 2."""
    out = judge(**case((0.125, -0.25), (-0.125, 0.5), D=(4096, 256), arm="llm-A") | {"c": 0})
    assert (out["m"], out["mean_e"], out["refused_by"]) == (-0.0625, 0.1875, ["c"])


def test_rows_are_matched_by_their_pair_and_not_by_their_place():
    """4.2: "the comparison is paired on the same shocks", "using naive and oracle runs on the same dev pairs". The files need not list the
    pairs in one order, nor need an anchor's rows come from one run. And the rows stay as they are, since a loop passes them again."""
    x = case([i / 64 for i in range(30)], [i / 32 for i in range(30)])
    want = judge(**x)
    for i, name in enumerate((*LISTS, "pairs")):
        x[name] = random.Random(i).sample(x[name], 30)
    for name in LISTS[2:]:
        x[name][7]["run_id"] = "R-9"
    before = json.dumps(x)
    got = judge(**x)
    assert [got[k] for k in ("m", "c", "mean_e")] == pytest.approx([want[k] for k in ("m", "c", "mean_e")], rel=1e-12)
    assert want["m"] == 14.5 / 64 and json.dumps(x) == before


# ------------------------------------------------------------------ a pair without NS
def without_two(mean, arm="heuristic"):
    """28 pairs around this mean, and two more, on which D is 0 and below 0 and the attempt earns much more."""
    x = case(around(mean, 0.05, 28) + [40.0, 40.0], bound=64, arm=arm)
    for i, gap in ((28, 0), (29, -512)):
        x["oracle"][i]["profit"] = x["naive"][i]["profit"] + gap
    return x


@pytest.mark.parametrize("arm, c, mean, kept", [("heuristic", "paired", 0.0193, True), ("heuristic", "paired", 0.0192, False),
                                                ("heuristic", "paired", 0.0189, False), ("ppo", SCORES, 0.1038, True), ("ppo", SCORES, 0.1037, False)])
def test_a_pair_whose_gap_is_not_above_zero_is_left_out_and_listed(arm, c, mean, kept):
    """5.4: "`D(w,s) <= 0`: NS is undefined on that pair for every arm. The pair leaves every NS analysis; … it is listed and counted." Then 30
    "becomes the number of pairs left" (4.7; event 3972, 1). By hand: n is 28 and sd is 0.05 sqrt(28/27), so sd² / n is 0.0025 / 27. That
    makes c = 0.1 / sqrt(27) = 0.019245, and with ppo's training noise 2 sqrt(0.0025/27 + 0.0026) = 0.103780. With 30 they would be 0.018592
    and 0.103661, and 0.0189 and 0.1037 would be kept."""
    out = judge(**without_two(mean, arm) | {"c": c})
    assert sorted(out["undefined"]) == [["dev-6", 1003], ["dev-6", 1004]]
    limit = 2 * math.sqrt(0.0025 / 27 + (0.0026 if arm == "ppo" else 0))
    assert (out["m"], out["c"], out["mean_e"]) == (pytest.approx(mean), pytest.approx(limit), TINY)
    assert (out["kept"], out["refused_by"]) == (kept, [] if kept else ["c"])


def test_ns_h_is_looked_at_on_such_a_pair_too():
    """4.2: "`NS_h` above 0.95 on any dev pair". Its gap is that of the hindsight bound (5.4), which can be above 0 where D is not (event
    3972, 2)."""
    x = without_two(0.1)
    assert judge(**x)["stops"] == [] and x["attempt"][29]["profit"] - x["naive"][29]["profit"] == 40.25 * 2048
    x["hindsight"][29]["hindsight_bound"] = x["naive"][29]["profit"] + 41 * 2048
    assert judge(**x)["stops"] == ["NS_h above 0.95"]


# ------------------------------------------------------------------ the stops
@pytest.mark.parametrize("ns, d, stops", [
    (0.875, [0.125] * 30, []), (0.875, [0.125] * 29 + [0.125 + TINY], ["score above 1"]), (0.5, [0.125] * 29 + [3.0], []),
    (0.25, [0.25] * 30, []), (0.25, [0.25] * 29 + [0.25 + TINY], ["gain above 0.25"]), (0.875, [0.5] * 30, ["score above 1", "gain above 0.25"])],
    ids=["a score of 1", "just above 1", "one pair above 1", "a gain of 0.25", "just above 0.25", "both"])
def test_an_implausible_score_is_reported_and_changes_no_verdict(ns, d, stops):
    """4.2: "the score looks implausible: a dev score above 1, an improvement of more than 0.25 over the kept score in one attempt … The
    second case triggers a red-team audit, not a discard." The dev score is "the mean NS over those episodes": one pair above 1 is none."""
    out = judge(**case(d, ns=ns))
    assert (out["stops"], out["kept"]) == (stops, True)


def test_a_refused_attempt_can_have_an_implausible_score():
    out = judge(**case([0.0] * 30, ns=1.5))
    assert (out["stops"], out["kept"]) == (["score above 1"], False)


@pytest.mark.parametrize("profit, stops", [(950, []), (951, ["NS_h above 0.95"])])
def test_ns_h_is_taken_from_the_bound_and_not_from_the_profit_of_hindsights_episode(profit, stops):
    """5.4: "`NS_h = (J - J_naive) / (J_hindsight - J_naive)`, with `J_hindsight` the field `hindsight_bound`, never the profit of hindsight's own
    episode." """
    assert judge(**third(naive=0, oracle=800, kept=700, attempt=profit, hindsight=500, bound=1000))["stops"] == stops


def test_what_the_kept_version_earned_is_not_the_attempts():
    assert judge(**third(naive=0, oracle=800, kept=1010, attempt=700, bound=1000))["stops"] == []


@pytest.mark.parametrize("naive, oracle, has_ns_h", [(0, 2**19, True), (0, -1, True), (MILLION, MILLION, False)], ids=["with NS", "without NS", "without NS_h"])
@pytest.mark.parametrize("over, above", [(0.005, False), (0.02, True)])
def test_an_attempt_that_earned_more_than_the_bound_is_reported_on_any_pair(naive, oracle, has_ns_h, over, above):
    """4.5: a validity failure is that "an arm beats the hindsight bound on a pair", and it asks for more than 4.2's audit. So it has an entry of
    its own beside that on NS_h, also where naive earned all that the bound allows and there is no NS_h (event 3972, A). The bound is a million
    here, and D-0345's rule leaves a hundred-millionth of the profit, a hundredth."""
    out = judge(**third(naive=naive, oracle=oracle, kept=9e5, attempt=MILLION + over, bound=MILLION))
    assert out["stops"] == ["above the bound"] * above + ["NS_h above 0.95"] * has_ns_h


@pytest.mark.parametrize("under, refused", [(0, False), (0.005, False), (0.02, True)])
def test_a_bound_below_what_naive_earned_is_refused(under, refused):
    """Naive is an arm too (event 3972, A). Within D-0345's rule the bound is naive's own profit, and the pair has no NS_h: S5 leaves out "a pair on
    which `D_h` is not above zero". A negative gap would make a high NS_h of the attempt's loss of 8."""
    x = third(naive=MILLION, oracle=MILLION, kept=9e5, attempt=MILLION - 8, bound=MILLION - under)
    if refused:
        with pytest.raises(ValueError, match="dev-1"):
            judge(**x)
    else:
        assert judge(**x)["stops"] == []


@pytest.mark.parametrize("over, refused", [(0, False), (0.005, False), (0.02, True)])
def test_an_oracle_above_the_bound_is_refused(over, refused):
    """The one test here by the author of analysis/keep.py, for a case that the lead settled before the code: 4.5 calls hindsight "an upper bound on every
    arm's profit on the same pair", and oracle is an arm. So the pair is refused like a bound below naive's profit, by D-0345's rule."""
    x = third(naive=0, oracle=MILLION + over, kept=9e5, attempt=8e5, bound=MILLION)
    if refused:
        with pytest.raises(ValueError, match="(?=.*oracle)(?=.*dev-1)"):
            judge(**x)
    else:
        assert judge(**x)["stops"] == []


def test_naive_alone_above_the_bound_is_refused():
    """4.5: "an arm beats the hindsight bound on a pair", and "a bound below naive is refused with the pair named" (event 3972, A), whatever oracle earned.
    In the test on naive above, oracle earned the same and is refused too. Here it is below the bound, so D is below 0, and a pair that is only left out
    would hide the failure."""
    with pytest.raises(ValueError, match="(?=.*naive)(?=.*dev-1)"):
        judge(**third(naive=MILLION + 0.02, oracle=MILLION - 8, kept=9e5, attempt=8e5, bound=MILLION))


def test_what_is_above_the_bound_is_said_by_the_one_rule_there_is(monkeypatch):
    """D-0345, point 4, has it in analysis/confirm.py, and keep.py has no second copy: with another rule in its place, judge() answers by that."""
    from analysis import confirm, keep
    assert getattr(keep, "above", confirm.above) is confirm.above
    x = third(naive=0, oracle=400, kept=500, attempt=600, bound=1000)
    assert judge(**x)["stops"] == []
    for module in (confirm, keep):
        monkeypatch.setattr(module, "above", lambda profit, bound: profit > bound - 500, raising=False)
    assert judge(**x)["stops"] == ["above the bound"]


@pytest.mark.parametrize("reasons, out", [
    (["a", "a", "a"], True), (["b", None, "a", "a", "a"], True), (["a", "a"], False), ([], False), (["a", "a", None], False), (["a", "a", None, "a"], False),
    (["a", "a", "b", "a"], False), (["a", "b", "b"], False), ([None, None, None], False), ([["load", "KeyError"]] * 3, True)])
def test_three_crashes_in_a_row_for_the_same_reason(reasons, out):
    """4.2: "An arm stops before `N` only if: 1. three attempts in a row crash for the same reason"."""
    from analysis.keep import crashed_out
    assert crashed_out(reasons) is out


# ------------------------------------------------------------------ attempt 0
@pytest.mark.parametrize("ns, stops", [(-3.0, []), (1.0, []), (1.0 + TINY, ["score above 1"]), (7.75, ["score above 1", "NS_h above 0.95"]),
                                       (9.0, ["above the bound", "score above 1", "NS_h above 0.95"])])
def test_the_first_version_is_kept_whatever_its_score_and_its_score_is_looked_at(ns, stops):
    """4.2: "Attempt 0 is the arm as first written", and the rule compares attempt `i` "with the version currently kept"; 9.8: "The first one
    that is scored becomes the kept version, whatever its score". Only the stop on a gain asks for a kept version."""
    x = case([0.0] * 30, ns=ns)
    out = judge(**x | {"attempt": x["kept"], "kept": None})
    assert [out[k] for k in ("m", "c", "mean_e", "kept", "refused_by", "stops")] == [None, None, None, True, [], stops]


# ------------------------------------------------------------------ what is refused
def lacks(name):
    return lambda x: x[name].pop(7)


def twice(name):
    return lambda x: x[name].append(dict(x[name][7]))


def changes(name, field, value, *where):
    def change(x):
        for i in where or range(30):
            x[name][i][field] = value
    return change


def more(name):
    return lambda x: x[name].append(x[name][7] | {"eval_seed": 1030})


LISTS = ("attempt", "kept", "naive", "oracle", "hindsight")
REFUSED = {
    **{f"a pair is missing in {x}": (lacks(x), "dev-2") for x in LISTS}, **{f"a pair is twice in {x}": (twice(x), "dev-2") for x in LISTS},
    "the attempt has a pair of the guard's (9.5)": (more("attempt"), "dev-2"), "the kept version has one": (more("kept"), "dev-2"),
    "all have another pair than the evaluator's": (lambda x: [r.update(eval_seed=1030) for name in LISTS for r in x[name][7:8]], "dev-2"),
    "two runs in the attempt": (changes("attempt", "run_id", "R-3", 7), "R-3"), "two runs in the kept version": (changes("kept", "run_id", "R-3", 7), "R-3"),
    "two training seeds in the attempt": (changes("attempt", "train_seed", 1, 7), "train_seed"),
    "two arms in the attempt": (changes("attempt", "arm", "pto", 7), "pto"), "the kept version is another arm's": (changes("kept", "arm", "pto"), "pto"),
    "the kept version has another training seed": (changes("kept", "train_seed", 0), "train_seed"),
    "naive's rows are another arm's": (changes("naive", "arm", "heuristic"), "naive"),
    "oracle's rows are oracle-list's": (changes("oracle", "arm", "oracle-list"), "oracle-list"),
    "hindsight's rows are oracle's": (changes("hindsight", "arm", "oracle"), "hindsight"),
    **{f"{x} played another file of a world": (changes(x, "world_sha256", "sha of another", 7), "dev-2") for x in LISTS},
    **{f"{x} has no profit before the tail": (changes(x, "profit_before_tail", None, 7), "profit_before_tail") for x in LISTS[:2]},
    "a pair has no bound": (changes("hindsight", "hindsight_bound", None, 7), "hindsight_bound"),
    "no pair has a gap above 0": (lambda x: [r.update(profit=-1e6) for r in x["oracle"]], r"\bD\b")}


@pytest.mark.parametrize("change, said", REFUSED.values(), ids=REFUSED)
def test_what_would_have_to_be_guessed_is_refused(change, said):
    """4.2: the rule compares two versions of one arm "on the evaluator's own pairs", "paired on the same shocks", and a tuning attempt "is one
    registered `tune` run". Every case here would give a number all the same if it were not looked for."""
    x = case([0.125] * 30, 0.125)
    assert judge(**x)["kept"] is True
    change(x)
    with pytest.raises(ValueError, match=said):
        judge(**x)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf], ids=str)
@pytest.mark.parametrize("name, field", [*((x, "profit") for x in LISTS[:4]), *((x, "profit_before_tail") for x in LISTS[:2]), ("hindsight", "hindsight_bound")])
def test_a_value_that_is_not_finite_is_refused(name, field, value):
    """A reading: no sentence has the word. In 5.1 each value is an aggregate over the episode, and in 4.5 the bound is a "proven bound", so neither can be NaN
    or infinite. Python's json reads both all the same. Taken as they are, a NaN of naive or oracle would drop the pair as if D were 0 or less, an infinite
    bound would silence the stop on NS_h, and an attempt would be refused, or a prompt kept, for a number that nobody earned."""
    x = case([0.125] * 30, 0.125)
    changes(name, field, value, 7)(x)
    with pytest.raises(ValueError, match=rf"\b{field}\b"):
        judge(**x)


@pytest.mark.parametrize("name", LISTS[2:])
def test_what_a_reference_arm_earned_before_the_tail_is_not_asked_for(name):
    """4.2: the `e_e` are the paired difference of the two versions "in profit summed over the days before the tail (`profit_before_tail`, 5.1), divided by the
    same pair's `D`", and section 0 makes D of `profit`. So a null there, which 5.1 allows, leaves nothing to guess and changes nothing."""
    x = case([0.125] * 30, 0.125)
    want = judge(**x)
    changes(name, "profit_before_tail", None)(x)
    assert judge(**x) == want


ROWS = {"heuristic": ["paired"], "pto": ["paired"], "pac-A": ["paired"], "pac-B": ["paired"], "ppo": [SCORES],
        "llm-A": [0], "llm-B": [0], "llm-C": [0]}


@pytest.mark.parametrize("c", ["paired", SCORES, 0], ids=["paired", "scores", "0"])
@pytest.mark.parametrize("arm", [*ROWS, "naive", "ppo-ref", "sft-small"])
def test_an_arm_is_judged_by_its_own_row_of_the_table_and_by_no_other(arm, c):
    """4.2's table, whose rows stand above. ppo with "paired" would leave out the noise of training and keep attempts far too easily; heuristic and
    pto have the paired form only, also if their fitting draws ("It has no further term"), since three scores would raise the bar for the arms
    that ppo is compared with, and never 0 (event 3972, B). The refusal of three scores for them names c, the arm and the form that 4.2 has. The
    last three arms have no row. Attempt 0 has no threshold yet, but a loop that passes the wrong form learns it there."""
    x = case([0.125] * 30, 0.125, arm=arm) | {"c": c}
    for kept in (x["kept"], None):
        if c in ROWS.get(arm, []):
            assert judge(**x | {"kept": kept})["kept"] is True
        else:
            said = rf"(?=.*\bc\b)(?=.*{arm})(?=.*paired)" if arm in ("heuristic", "pto") and c == SCORES else arm
            with pytest.raises(ValueError, match=said):
                judge(**x | {"kept": kept})


@pytest.mark.parametrize("seed", [1, 100, None])
def test_an_attempt_of_ppo_was_trained_with_seed_0(seed):
    """4.3: "tuning attempts use training seed 0". Else a second seed of one file could pass for an improvement (event 3972, C)."""
    x = case([0.125] * 30, 0.125, arm="ppo") | {"c": SCORES}
    assert judge(**x)["kept"] is True
    for name in ("attempt", "kept"):
        changes(name, "train_seed", seed)(x)
    for kept in (x["kept"], None):
        with pytest.raises(ValueError, match="train_seed"):
            judge(**x | {"kept": kept})


@pytest.mark.parametrize("c", [0.02, 1, "zero", "", None, (), (0.4, 0.5), (0.4, 0.5, 0.6, 0.7)])
def test_only_the_three_forms_of_the_threshold_are_taken(c):
    """4.2's table has three. A threshold that somebody typed is not one of them."""
    with pytest.raises(ValueError, match=r"\bc\b"):
        judge(**case([0.125] * 30, arm="ppo" if isinstance(c, tuple) else "heuristic") | {"c": c})


@pytest.mark.parametrize("c", [0.02, -0.02])
def test_a_prompt_has_no_other_number_than_0(c):
    """4.2: "`llm-*` prompts | 0"; "the prompts only with 0" (event 3972, B). The test above has an arm that may not have 0 either, so it does not show that a
    typed number is told from 0. As the threshold, one above 0 would refuse gains that 9.5 keeps, and one below 0 would keep losses."""
    with pytest.raises(ValueError, match=r"\bc\b"):
        judge(**case([0.125] * 2, 0.125, arm="llm-A") | {"c": c})


@pytest.mark.parametrize("c", [(math.nan, 0.42, 0.47), (0.40, math.inf, 0.47), (0.40, 0.42, -math.inf)], ids=str)
def test_three_scores_are_three_finite_numbers(c):
    """4.2: "the sample variance of the three pilot seeds' dev scores". These have none: the threshold would be NaN, no gain is above that, and every attempt
    of ppo would be refused as if by noise. Attempt 0 has no threshold yet, but the loop learns it there."""
    x = case([0.125] * 30, 0.125, arm="ppo") | {"c": c}
    for kept in (x["kept"], None):
        with pytest.raises(ValueError, match=r"\bc\b"):
            judge(**x | {"kept": kept})


def test_the_threshold_has_no_default():
    """A loop that leaves it out would else play by another arm's rule."""
    x = case([0.125] * 30)
    del x["c"]
    with pytest.raises(TypeError, match="'c'"):
        judge(**x)


@pytest.mark.parametrize("arm, c", [("heuristic", "paired"), ("ppo", (0.4, 0.5, 0.6))])
def test_a_single_pair_has_no_standard_deviation(arm, c):
    """4.2: it "divides by `n - 1`"."""
    with pytest.raises(ValueError, match="pair"):
        judge(**case([0.125], arm=arm) | {"c": c})


# ------------------------------------------------------------------ properties
def test_what_it_returns_can_be_written_down():
    """Every loop keeps it in its run's result.json."""
    out = judge(**case(around(0.1, 0.05)))
    assert json.loads(json.dumps(out)) == out and type(out["kept"]) is bool


sixty_fourths = st.integers(-32, 32).map(lambda x: x / 64)


@settings(max_examples=60, deadline=None, derandomize=True, database=None)
@given(d=st.lists(sixty_fourths, min_size=2, max_size=30), e=sixty_fourths, unit=st.lists(st.sampled_from([0.25, 1, 4]), min_size=30, max_size=30),
       more=st.lists(st.integers(-512, 512), min_size=30, max_size=30),
       rule=st.sampled_from([("heuristic", "paired"), ("llm-B", 0), ("ppo", (0.25, 0.5, 0.5))]))
def test_no_currency_or_fixed_income_of_a_pair_moves_the_verdict(d, e, unit, more, rule):
    """Section 0: NS is a share of the pair's own gap. So multiplying every profit of a pair by one number above 0, and adding one number to all
    of them, changes nothing. And an attempt that beats the kept version cannot also be beaten by it."""
    x = case(d, e, arm=rule[0]) | {"c": rule[1]}
    want = judge(**x)
    assert want["m"] == pytest.approx(sum(d) / len(d), abs=1e-12)
    assert want["kept"] is (want["m"] > want["c"] and e > 0)
    back = judge(**x | {"attempt": x["kept"], "kept": x["attempt"]})
    assert (back["m"], back["c"], back["mean_e"]) == (pytest.approx(-want["m"]), pytest.approx(want["c"]), pytest.approx(-want["mean_e"]))
    assert not (back["kept"] and want["kept"])
    for name in LISTS:
        for i, row in enumerate(x[name]):
            for field in ("profit", "hindsight_bound"):
                row[field] = row[field] if row[field] is None else row[field] * unit[i] + more[i]
            row["profit_before_tail"] = row["profit_before_tail"] * unit[i] + more[i]
    assert judge(**x) == want
