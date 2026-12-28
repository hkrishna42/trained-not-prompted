"""7.3's summaries, 7.4's second list with S1 to S3, S6 and 5.4's small gaps. The answers are in sections 2 to 6 and 12 of
docs/review_responses/T3.7d-expected.md, written before this file and before analysis/describe.py."""
from dataclasses import replace

import constructed as C
import numpy as np
import pytest
from arms import NAN, cents, data
from campaigns import (
    OPERATIONS,
    PAIRS,
    W1,
    W2,
    checked,
    light,
    oracle_list,
    part,
    put,
    rows,
    said,
    small_models,
    tier2,
    whole,
)
from scipy.stats import trim_mean
from test_results import the_size_of_the_constructed_design  # noqa: F401

from analysis import confirm as A
from analysis import describe as D
from analysis import records as R

ARMS = {"heuristic": lambda i, k: 150.0 - i, "pto": lambda i, k: 140.0 - i, "ppo": lambda i, k: 65.5 + k}
ALL = ("naive", "oracle", "hindsight", *ARMS)
SECONDARY = "(secondary, unadjusted, one of N secondary intervals)"
NOT_YET = "days on which a fallback acted: not yet counted again (T4.9)"


def about(*x):
    return pytest.approx(x[0] if len(x) == 1 else x, abs=1e-9)


def worlds_of(*sizes):
    """The pairs of worlds with so many seeds each."""
    return [(f"W{i}", s) for i, n in enumerate(sizes) for s in range(n)]


# ------------------------------------------------------------------------------------------------ 2. the bootstrap
@pytest.mark.parametrize("values, sizes, n, estimate, ends", [
    ([0.2, 0.6], (2,), 2, 0.4, (0.2, 0.6)), ([0, 0.4, 0.2, 0.2], (2, 2), 4, 0.2, (0.1, 0.3)), ([[0.1, 0.5]], (1,), 1, 0.3, (0.1, 0.5)),
    ([0.2, NAN], (2,), 1, 0.2, (0.2, 0.2)), ([[0.1, NAN], [0.3, 0.5]], (1, 1), 2, 0.25, (0.2, 0.5))])
def test_the_bootstrap_by_hand(values, sizes, n, estimate, ends):
    s = D.summary(values, worlds_of(*sizes))
    assert (s["pairs"], s["mean"], s["iqm"]) == (n, about(estimate), about(estimate))
    assert s["mean_95"] == about(*ends) and s["iqm_95"] == about(*ends)


def test_the_worlds_are_kept_apart():
    assert D.summary([0, 0.4, 0.2, 0.2], worlds_of(4))["mean_95"] == about(0.05, 0.35)


def test_the_heuristics_figures():
    s = D.summary([0.50 - 0.01 * i for i in range(8)], PAIRS)
    assert (s["pairs"], s["mean"], s["iqm"], s["median"]) == (8, *[about(0.465)] * 3)
    assert s["mean_95"] == about(0.4575, 0.4725) and s["median_95"] == about(0.455, 0.475)


def test_no_value_at_all():
    assert D.summary([NAN, NAN], worlds_of(2)) == {"pairs": 0, **dict.fromkeys(("mean", "mean_95", "iqm", "iqm_95", "median", "median_95"))}


def test_the_same_pairs_are_drawn_with_one_and_with_ten_training_seeds():
    worlds = tuple(w for w, _ in PAIRS)
    (one, _), (ten, picks) = A.draws(worlds, 1), A.draws(worlds, 10)
    assert one.shape == (20_000, 8) and (one == ten).all() and picks.shape == (10, 20_000) and (picks.sum(0) == 10).all()
    assert (one[:, :4] < 4).all() and (one[:, 4:] > 3).all(), "each world keeps its number of pairs"


def drawn_in_full(pairs, *seeds):
    """20,000 resamples written out: the places of the pairs in each, and for each number of training seeds the places of those, in the order in
    which 7.3's generator gives them."""
    worlds = [w for w, _ in pairs]
    places = [[i for i, x in enumerate(worlds) if x == w] for w in sorted(set(worlds))]
    out = []
    for k in seeds:
        rng = np.random.default_rng(20261223)
        at = [rng.integers(0, len(p), size=(20_000, len(p))) for p in places]
        chosen = [[p[j] for p, x in zip(places, at, strict=True) for j in x[r]] for r in range(20_000)]
        out.append((chosen, rng.integers(0, k, size=(20_000, k)) if k > 1 else np.zeros((20_000, 1), int)))
    return out


def mean_of(values):
    left = [x for x in values if not np.isnan(x)]
    return sum(left) / len(left) if left else NAN


def constructed_values(seed, n, k):
    """Values on a coarse grid, so that ties are common, a fifth of them missing."""
    rng = np.random.default_rng(seed)
    v = rng.integers(-3, 8, size=(n, k)) / 10
    v[rng.random(v.shape) < 0.2] = NAN
    return v


@pytest.mark.parametrize("seed, sizes, k", [(1, (4, 5, 3), 1), (2, (2, 1, 4), 3), (3, (1, 1, 2), 3)])
def test_every_resample_written_out(seed, sizes, k):
    pairs = worlds_of(*sizes)
    v = constructed_values(seed, len(pairs), k)
    found, [(chosen, picks)], statistics = D.summary(v, pairs), drawn_in_full(pairs, k), {
        "mean": np.mean, "iqm": lambda x: trim_mean(x, 0.25), "median": np.median}
    values = [x for x in map(mean_of, v) if not np.isnan(x)]
    resamples = [[x for i in places if not np.isnan(x := mean_of(v[i, own]))] for places, own in zip(chosen, picks, strict=True)]
    assert found["pairs"] == len(values)
    for name, statistic in statistics.items():
        assert found[name] == pytest.approx(statistic(values), abs=1e-12)
        ends = np.quantile([statistic(x) for x in resamples if x], (0.025, 0.975))
        assert found[f"{name}_95"] == pytest.approx(tuple(ends), abs=1e-12)


def test_every_resample_of_the_second_list_written_out():
    pairs = worlds_of(4, 5, 3)
    a, b = constructed_values(4, 12, 3), constructed_values(5, 12, 1)
    found = D.paired(a, b, pairs)
    (chosen, picks), (same, _) = drawn_in_full(pairs, 3, 1)
    assert chosen == same

    def figures(two):
        """two: the pairs' values of both arms."""
        two = [(x, y) for x, y in two if not np.isnan(x) and not np.isnan(y)]
        d = [round(x - y, 12) for x, y in two]
        return (trim_mean([x for x, _ in two], 0.25) - trim_mean([y for _, y in two], 0.25), trim_mean(d, 0.25),
                np.mean([1.0 if x > 0 else 0.5 if x == 0 else 0.0 for x in d])) if two else None
    of_all = figures([(mean_of(x), y[0]) for x, y in zip(a, b, strict=True)])
    resamples = [x for places, own in zip(chosen, picks, strict=True) if (x := figures([(mean_of(a[i, own]), b[i, 0]) for i in places]))]
    for j, name in enumerate(("difference_of_iqms", "iqm_of_differences", "p_first_above")):
        assert found[name] == pytest.approx(of_all[j], abs=1e-12)
        assert found[f"{name}_95"] == pytest.approx(tuple(np.quantile([x[j] for x in resamples], (0.025, 0.975))), abs=1e-12)


def test_the_worked_case_of_t37e():
    """One pair differs from the others of its world, so the ends follow from how often it is drawn (section 4 of T3.7e-expected.md)."""
    s = D.summary([0.4, 0.2, 0.2, 0.2, 0.1, 0.1, 0.1, 0.1], worlds_of(4, 4))
    assert (s["mean"], s["mean_95"], s["iqm"], s["iqm_95"]) == (about(0.175), about(0.15, 0.225), about(0.15), about(0.15, 0.2))


def test_a_ratio_of_sums():
    value, ends = D.ratio([10, 90], [100, 300], worlds_of(2))
    assert (value, ends) == (about(0.25), about(0.1, 0.3)) and D.ratio([0, 0], [0, 0], worlds_of(2)) == (None, None)


def test_a_ratio_of_sums_over_the_training_seeds():
    """Episodes with something over all episodes. On the first pair the second seed lost its one, so the mean of the pairs' own shares would be 1/2."""
    value, ends = D.ratio([[1, 0], [0, 0]], [[1, 0], [1, 1]], worlds_of(2))
    assert (value, ends) == (about(1 / 3), about(0, 1))


def test_every_resample_of_a_ratio_written_out():
    pairs, v = worlds_of(4, 5, 3), np.abs(constructed_values(6, 12, 3))
    top, under = np.nan_to_num(v), ~np.isnan(v)
    value, ends = D.ratio(top, under, pairs)
    shares = [sum(top[i, k] for i in places for k in own) / n for places, own in zip(*drawn_in_full(pairs, 3)[0], strict=True) if (n := sum(under[i, k] for i in places for k in own))]
    assert value == pytest.approx(top.sum() / under.sum(), abs=1e-12) and ends == pytest.approx(tuple(np.quantile(shares, (0.025, 0.975))), abs=1e-12)


# --------------------------------------------------------------------------------------------------- 3. per arm
def arm_rows(c, arms=ALL, pairs=PAIRS):
    return {r["arm"]: r for r in D.per_arm(c, arms, pairs, set())}


def test_the_table_per_arm():
    used = set()
    found = {r["arm"]: r for r in D.per_arm(light(ARMS), ALL, PAIRS, used)}
    for arm, (episodes, ns, ns_h, profit) in {"naive": (8, "0.000", "0.000", "100.0"), "oracle": (8, "1.000", "0.667", "200.0"),
                                              "hindsight": (8, "1.500", "1.000", "250.0"), "heuristic": (8, "0.465", "0.310", "146.5"),
                                              "pto": (8, "0.365", "0.243", "136.5"), "ppo": (80, "0.700", "0.467", "170.0")}.items():
        r = found[arm]
        assert (r["pairs"], r["episodes"], r["iqm"], r["mean"], r["median"], r["mean_NS_h"], r["mean_profit"], r["own_errors"]) == (
            8, episodes, ns, ns, ns, ns_h, profit, ""), arm
        assert (r["pairs_NS_h"], r["pairs_profit"]) == (8, 8)
        assert r["warning"] == D.warning(PAIRS) and all(r[f"{what}_95"] for what in ("iqm", "mean", "median", "mean_NS_h", "mean_profit"))
    assert found["naive"]["iqm_95"] == "0.000 to 0.000" and found["heuristic"]["median_95"] == "0.455 to 0.475"
    assert [found["ppo"][str(k)] for k in C.PPO] == [f"0.{655 + 10 * k}" for k in range(10)] and not any(k in found["heuristic"] for k in map(str, C.PPO))
    assert used == {f"R-{arm}-None" for arm in ALL if arm != "ppo"} | {f"R-ppo-{k}" for k in C.PPO}


@pytest.mark.parametrize("cause, words", [("machine-lost", ""), (A.OWN, "1 episode lost to its own errors")])
def test_a_missing_episode_shortens_the_arms_own_row_alone(cause, words):
    lost = {"profit": lambda i, k: None if i == 0 else 150.0 - i, "cause": cause}
    found = arm_rows(light(ARMS | {"heuristic": lost}))
    r = found.pop("heuristic")
    assert (r["pairs"], r["episodes"], r["iqm"], r["mean"], r["own_errors"]) == (7, 7, "0.460", "0.460", words)
    assert {(x["pairs"], x["own_errors"]) for x in found.values()} == {(8, "")}


def test_a_gap_of_zero_leaves_the_pair_out_of_ns_and_not_of_the_profit():
    c = light(ARMS | {"oracle": lambda i, k: 200.0 if i else 100.0})
    found = arm_rows(c)
    assert {r["pairs"] for r in found.values()} == {7} and (found["heuristic"]["mean"], found["heuristic"]["mean_profit"]) == ("0.460", "146.5")
    assert found["heuristic"]["episodes"] == 8 and D.without_a_gap(c, PAIRS, set()) == [{"score": "NS", "pair": f"{W1}/0", "reason": "D is 0 or less"}]
    assert {(r["pairs_NS_h"], r["pairs_profit"]) for r in found.values()} == {(8, 8)}, "each figure with the pairs that it rests on"
    assert {r["pairs"] for r in D.metrics(c, ("heuristic",), PAIRS, set()) if "pairs" in r and r["metric"] in ("profit", "NS_h", "price clips")} == {8}, "D20"
    assert found["heuristic"]["mean_NS_h"] == "0.310", "its own gap is above zero there (D20)"


def test_a_world_without_any_gap_keeps_its_row():
    c = light(ARMS | {"oracle": lambda i, k: 200.0 if i > 3 else 100.0})
    r = next(r for r in D.per_world(c, ALL, PAIRS, set()) if (r["name"], r["arm"]) == (W1, "heuristic"))
    assert (r["pairs"], r["episodes"], r["iqm"], r["iqm_95"], r["mean"], r["mean_profit"]) == (0, 4, "", "", "", "148.5") and arm_rows(c)["heuristic"]["iqm"] == "0.445"
    assert next(r for r in D.profile(c, ALL, PAIRS, set()) if r["arm"] == "heuristic" and r["tau"] == "0.44")["share"] == "0.750"
    nowhere = light(ARMS | {"oracle": 100.0})
    assert D.profile(nowhere, ALL, PAIRS, set()) == [] and {r["pairs"] for r in arm_rows(nowhere).values()} == {0}


def test_a_pair_without_an_anchor_is_listed_with_its_own_reason():
    c = light(ARMS | {"oracle": lambda i, k: 200.0 if i != 5 else None, "naive": lambda i, k: 100.0 if i else None})
    assert D.without_a_gap(c, PAIRS, set()) == [{"score": score, "pair": f"{w}/{s}", "reason": f"no episode of {arm}"}
                                                for score, w, s, arm in (("NS", W1, 0, "naive"), ("NS", W2, 1, "oracle"), ("NS_h", W1, 0, "naive"))]
    found = arm_rows(c)
    assert {r["pairs"] for r in found.values()} == {6} and [(r["pairs_NS_h"], r["pairs_profit"]) for r in (found["heuristic"], found["naive"], found["oracle"])] == [(7, 8), (7, 7), (6, 7)]


@pytest.mark.parametrize("bound, reason, of_its_profit", [({"profit": lambda i, k: 240.0 if i else None, "hindsight_bound": 250.0}, "no episode of hindsight", 7),
                                                          ({"hindsight_bound": lambda i, k: 250.0 if i else 100.0}, "D_h is 0 or less", 8)])
def test_a_pair_without_ns_h_has_its_own_reason(bound, reason, of_its_profit):
    """5.4: "A missing `hindsight` episode does the same to `NS_h` only". prof-stats' second minor: no list had this pair, and no row the number of its pairs."""
    c = light(ARMS | {"hindsight": bound})
    found = arm_rows(c)
    assert D.without_a_gap(c, PAIRS, set()) == [{"score": "NS_h", "pair": f"{W1}/0", "reason": reason}]
    r = found["heuristic"]
    assert [r[x] for x in ("pairs", "mean", "pairs_NS_h", "mean_NS_h", "pairs_profit", "mean_profit")] == [8, "0.465", 7, "0.307", 8, "146.5"]
    assert (found["hindsight"]["pairs_NS_h"], found["hindsight"]["pairs_profit"]) == (7, of_its_profit)


@pytest.mark.parametrize("config, gone, pair, of_ns_h", [({"above_bound": {f"ppo/{W1}/2/103": "D-0901"}}, "oracle", 0, ("", "not available (D-0901)")),
                                                         ({"fallback": "D-0901"}, "hindsight", 1, (7, "0.308"))])
def test_no_list_for_ns_h_where_there_is_none(config, gone, pair, of_ns_h):
    """D51. oracle lost pair 0 and hindsight pair 1. Only the one that ends NS's gap in this run is listed. Under the fallback NS and NS_h are one: 323/7 of 150."""
    lost = {"hindsight": {"profit": lambda i, k: 240.0 if i != 1 else None, "hindsight_bound": 250.0}, "oracle": lambda i, k: 200.0 if i else None}
    c = A.fallback(light(ARMS | lost, **config))
    assert D.without_a_gap(c, PAIRS, set()) == [{"score": "NS", "pair": f"{W1}/{pair}", "reason": f"no episode of {gone}"}]
    r = arm_rows(c, ("heuristic",))["heuristic"]
    assert (r["pairs"], (r["pairs_NS_h"], r["mean_NS_h"]), r["pairs_profit"]) == (7, of_ns_h, 8)


def test_the_profile():
    found = D.profile(light(ARMS), ALL, PAIRS, set())

    def at(arm, tau, found=found):
        """The row of a grid point or, where it has none, of the last one before it."""
        return [r for r in found if r["arm"] == arm and float(r["tau"]) < tau + 1e-9][-1]
    assert [at("heuristic", tau)["share"] for tau in (0.43, 0.47, 0.50, 0.51)] == ["1.000", "0.500", "0.125", "0.000"]
    assert at("heuristic", 0.47)["share_95"] == "0.500 to 0.500" and at("heuristic", 0.50)["share_95"] == "0.000 to 0.375"
    for arm in ALL:
        own = [r["tau"] for r in found if r["arm"] == arm]
        assert (own[0], own[-1]) == ("0.00", "1.50"), "one grid for all arms (D15)"
    odd = D.profile(light({"naive": 0.0, "oracle": 1.0, "pac-A": lambda i, k: 0.1 + 0.7 if i < 4 else 0.795}), ("naive", "oracle", "pac-A"), PAIRS, set())
    assert 0.1 + 0.7 < 0.8 and [at("pac-A", tau, odd)["share"] for tau in (0.79, 0.80, 0.81)] == ["1.000", "0.500", "0.000"], "at the grid point but for rounding"


@pytest.mark.parametrize("seeds, begins", [(1, "With one seed per world"), (2, "With two seeds per world"), (4, "With 4 evaluation seeds per world"), (6, "")])
def test_the_profile_has_the_warning_of_its_pairs(seeds, begins):
    """7.3 wants it with every bootstrap interval on few seeds, and these bands are such intervals (prof-stats' first finding)."""
    pairs = [(w, s) for w in C.WORLDS for s in range(seeds)]
    found = D.profile(light(ARMS, pairs), ALL, pairs, set())
    assert {r["arm"] for r in found} == {*ALL} and {r["warning"] for r in found} == {D.warning(pairs)}
    assert D.warning(pairs).startswith(begins) and bool(D.warning(pairs)) == bool(begins)


def test_the_rows_per_world_and_per_store():
    found = {(r["level"], r["name"], r["arm"]): r for r in D.per_world(light(ARMS), ALL, PAIRS, set())}
    for name, arm, *expected in ((W1, "heuristic", "0.485", "0.485", "148.5", 4), (W1, "ppo", "0.700", "0.700", "170.0", 40),
                                 (W2, "heuristic", "0.445", "0.445", "144.5", 4), (W2, "ppo", "0.700", "0.700", "170.0", 40)):
        r = found["world", name, arm]
        assert [r["iqm"], r["mean"], r["mean_profit"], r["episodes"]] == expected and r["iqm_95"] and r["mean_95"] and r["mean_profit_95"]
        assert "a factor of about 0.75" in r["warning"]
    assert len(found) == 2 * 2 * len(ALL) and D.store("CA_3-1234-2") == "CA_3" and D.store(W1) == "S1"
    pairs = [(w, s) for w in ("S1-100-1", "S1-100-2") for s in C.SEEDS]
    stores = [r for r in D.per_world(light(ARMS, pairs), ("heuristic",), pairs, set()) if r["level"] == "store"]
    assert [(r["name"], r["iqm"], r["episodes"]) for r in stores] == [("S1", "0.465", 8)]


@pytest.mark.parametrize("seeds, words", [
    (1, "With one seed per world these intervals carry no evaluation-seed variance."),
    (2, "With two seeds per world these intervals are too narrow (roughly 83% coverage, an analytic approximation)."),
    *((n, f"With {n} evaluation seeds per world, the within-world variance is understated by a factor of about {x}, so this interval is too narrow.")
      for n, x in ((3, "0.67"), (4, "0.75"), (5, "0.80"))), (6, ""), (10, "")])
def test_the_warning_for_few_seeds(seeds, words):
    pairs = [(f"W{i}", s) for i in range(6) for s in range(seeds)]
    assert D.warning(pairs) == words
    assert D.warning(pairs, dev=True) == f"{words} It also conditions on the 6 development worlds and says nothing about other stores.".strip()
    several = words.replace("so this interval is", "so these intervals are")
    assert D.warning(pairs, many=True) == several
    assert D.warning(pairs, dev=True, many=True) == f"{several} They also condition on the 6 development worlds and say nothing about other stores.".strip()
    assert D.warning([*pairs, *((f"W{i}", s) for i in (6, 7) for s in range(12))]) == words, "the world with the fewest decides"


# ------------------------------------------------------------------------------------------------ 4. the second list
def in_one_world(d):
    return replace(d, pairs=[("W1", i) for i in range(len(d.pairs))])


def figures(r):
    return [r[x] for x in ("difference", "difference_of_iqms", "iqm_of_differences", "p_first_above")]


def test_the_second_list_of_four_pairs():
    r = D.second_list("S1", data(cents(10, 20, 30, 90), cents(50, 0, 30, 10)))
    assert (r["list"], r["first"], r["second"], r["pairs"], figures(r)) == ("S1", "ppo", "heuristic", 4, ["0.150", "0.050", "0.100", "0.625"])
    assert r["difference_95"] == "no bound to no bound" and r["says"] == "too few pairs for a 95% interval" and r["in_N"] == 2


def test_the_second_list_of_c21():
    r = D.second_list("C2.1", A.gather(light(ARMS), "ppo", "heuristic", PAIRS, {0.0: {w: w for w in C.WORLDS}}, set(), {}))
    assert figures(r) == ["0.235", "0.235", "0.235", "1.000"] and (r["difference_95"], r["p_first_above_95"]) == ("0.213 to 0.257", "1.000 to 1.000")
    assert (r["says"], r["in_N"]) == (f"the 95% interval excludes zero {SECONDARY}", 3)
    assert [r[str(k)] for k in C.PPO] == [f"0.{190 + 10 * k}" for k in range(10)], "0.655 less 0.465, and so on"


@pytest.mark.parametrize("a, b, estimates, ends, p, p_ends", [
    (cents(20, 60), cents(0, 0), 0.4, (0.2, 0.6), 1, (1, 1)), (cents(30, 10), cents(10, 30), 0, (-0.2, 0.2), 0.5, (0, 1)),
    ([cents(10, 50)], [0.2], 0.1, (-0.1, 0.3), 1, (0, 1)), ([[0.1] * 10], [0.1], 0, (0, 0), 0.5, (0.5, 0.5))])
def test_the_intervals_of_the_second_list(a, b, estimates, ends, p, p_ends):
    r = D.second_list("S1", in_one_world(data(a, b)))
    assert figures(r)[1:] == [A.num(estimates), A.num(estimates), A.num(p)]
    assert [r[x] for x in ("difference_of_iqms_95", "iqm_of_differences_95", "p_first_above_95")] == [A.span(ends), A.span(ends), A.span(p_ends)]


def test_the_own_errors_of_the_arm_in_front():
    a, none = [0.3] * 6 + [-0.2, 0.3], np.zeros(8)
    lost = D.second_list("S1", data(a, none, a="pac-A", crashed=[("pac-A", (7, 0, 0))]))
    assert (lost["pairs"], lost["difference"], lost["difference_own_errors"]) == (7, "0.229", "pac-A: 0.175")
    assert lost["says"] == ("the 95% interval excludes zero on the episodes completed, and no longer does once the one episode that pac-A lost to its own errors is "
                            f"scored at its lowest result {SECONDARY}")
    assert lost["difference_95_own_errors"].startswith("pac-A: ") and lost["in_N"] == 4, "both intervals count"
    other = D.second_list("S1", data(a, none, a="pac-A", crashed=[("heuristic", (7, 0, 0))]))
    assert (other["pairs"], other["difference"], other["difference_own_errors"], other["says"]) == (
        7, "0.229", "heuristic: 0.237", f"the 95% interval excludes zero {SECONDARY}")


def test_own_errors_that_put_the_other_arm_in_front():
    r = D.second_list("S1", data([0.3] * 7 + [-0.05] + [0.0] * 100, np.zeros(108), a="pac-A", crashed=[("pac-A", (slice(8, None), 0, 0))]))
    assert (r["pairs"], r["difference"], r["difference_own_errors"]) == (8, "0.256", "pac-A: -0.027")
    assert r["says"] == ("the 95% interval excludes zero on the episodes completed, and excludes it on the other side once the 100 episodes that pac-A lost to its own "
                         f"errors are scored at its lowest result {SECONDARY}")


def test_what_a_row_says_of_its_intervals():
    level = D.second_list("S1", data([0.1, -0.1] * 4, np.zeros(8)))
    assert level["says"] == f"the 95% interval includes zero {SECONDARY}"
    outlier = D.second_list("S1", data([0.1] * 11 + [-1.0], np.zeros(12)))
    assert (outlier["difference"], outlier["difference_95"], outlier["iqm_of_differences_95"]) == ("0.008", "-0.175 to 0.100", "0.100 to 0.100")
    assert outlier["says"] == (f"the 95% interval includes zero {SECONDARY}; the interval of the difference of IQMs excludes zero; "
                               "the interval of the IQM of the paired differences excludes zero")
    own = D.second_list("C1 llm-A", data([0.1] * 8, np.zeros(8), b="llm-A"), own=True)
    assert own["says"] == "the 95% interval excludes zero (the interval of this comparison's own test, and none of the N secondary intervals)" and own["in_N"] == 2
    assert D.second_list("S1", data([NAN] * 3, np.zeros(3)))["says"] == "no pair left"
    four = D.second_list("S1", data([0.1, 0.2, 0.3, 0.4], np.zeros(4)))
    assert four["says"] == "too few pairs for a 95% interval" and four["difference_95"] == "no bound to no bound", "event 3644"
    assert all(float(four[f"{name}_95"].split(" to ")[0]) > 0 for name in ("difference_of_iqms", "iqm_of_differences")), "a bootstrap on four pairs can exclude zero"


def test_the_short_phrases_are_the_texts():
    """7.6's wording of a secondary result, 7.3's warnings and S7's label. The whole sentences are held in test_inputs.py and test_pilot.py."""
    text = " ".join((R.ROOT / "docs" / "RESEARCH_PROTOCOL.md").read_text().replace("**", "").replace("`", "").split())
    warnings = [D.warning([("W1", s) for s in range(n)]) for n in (1, 2, 5)]
    phrases = ("no evaluation-seed variance", "these intervals are too narrow (roughly 83% coverage, an analytic approximation)", "the within-world variance is understated by a factor of about 0.8")
    assert all(phrase in warning and phrase in text for phrase, warning in zip(phrases, warnings, strict=True))
    assert D.warning(worlds_of(*[5] * 6), dev=True, many=True).partition(". ")[2].replace("development", "dev").rstrip(".") in text
    assert D.second_list("S1", data([0.1] * 8, np.zeros(8)))["says"] in text and D.CURSE.partition(" {")[0] in text


# ------------------------------------------------------------------------------------------------- 5. S1, S2 and S3
def of(lab, families=("H2", "H1"), blocks=(2,)):
    c = checked(lab, families, blocks)
    res = A.results(c, families)
    D.add(res, A.fallback(c))
    return c, res


@pytest.fixture(scope="module")
def campaign(tmp_path_factory):
    """Section 1's campaign with blocks 2 and 3."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(A, "TEST_WORLDS", 2)
        patch.setattr(A, "TEST_SEEDS", 4)
        lab = whole(tmp_path_factory.mktemp("lab"), tier2())
        return lab, *of(lab)


SECOND = {("pac-A", "ppo"): ("S1, S2", "-0.635", "-0.657 to -0.613"), ("pac-A", "heuristic"): ("S1, S2", "-0.400", "-0.400 to -0.400"),
          ("heuristic", "pto"): ("S1", "0.100", "0.100 to 0.100"), ("pto", "pac-A"): ("S1", "0.300", "0.300 to 0.300"),
          ("llm-A-practice", "ppo"): ("S2, S3", "-0.435", "-0.457 to -0.413"), ("llm-A-practice", "heuristic"): ("S2, S3", "-0.200", "-0.200 to -0.200"),
          ("llm-A", "naive"): ("S3", "0.165", "0.143 to 0.187"), ("llm-A", "heuristic"): ("S3", "-0.300", "-0.300 to -0.300"),
          ("llm-A", "pto"): ("S3", "-0.200", "-0.200 to -0.200"), ("llm-A", "pac-A"): ("S3", "0.100", "0.100 to 0.100"),
          ("llm-A-practice", "naive"): ("S3", "0.265", "0.243 to 0.287"), ("llm-A-practice", "pto"): ("S3", "-0.100", "-0.100 to -0.100"),
          ("llm-A-practice", "pac-A"): ("S3", "0.200", "0.200 to 0.200"), ("llm-A", "oracle"): ("S3", "-0.835", "-0.857 to -0.813"),
          ("llm-A", "hindsight"): ("S3", "-1.335", "-1.357 to -1.313"), ("llm-A-practice", "oracle"): ("S3", "-0.735", "-0.757 to -0.713"),
          ("llm-A-practice", "hindsight"): ("S3", "-1.235", "-1.257 to -1.213")}
LISTED = {("ppo", "heuristic"): ("C2.1", "0.235", "0.213 to 0.257"), ("ppo", "pto"): ("C2.2", "0.335", "0.313 to 0.357"),
          ("ppo", "llm-A"): ("C1 llm-A", "0.535", "0.513 to 0.557")}


def second(res):
    return {(r["first"], r["second"]): r for r in rows(res, "second_list")}


def counted(res):
    return {r["null_value"]: r["intervals"] for r in rows(res, "intervals_of_describe")}


def test_the_secondary_comparisons(campaign):
    _, _, res = campaign
    found = second(res)
    assert len(rows(res, "second_list")) == len(found) and {k: (r["list"], r["difference"], r["difference_95"]) for k, r in found.items()} == SECOND | LISTED
    for (first, other), r in found.items():
        own = "(the interval of this comparison's own test, and none of the N secondary intervals)"
        assert r["says"] == f"the 95% interval excludes zero {own if r['list'].startswith('C1') else SECONDARY}"
        assert r["not_yet"] == (NOT_YET if first.startswith("llm") or other.startswith("llm") else "")
        assert r["second_is"] == {"oracle": "a reference policy that knows the true parameters", "hindsight": "a bound and no policy"}.get(other, "")
    assert [found["pac-A", "ppo"][str(k)] for k in (100, 109)] == ["-0.590", "-0.680"]
    assert (counted(res)["0"], counted(res)["0.5"]) == (59, 20)


def test_the_count_of_the_intervals_on_section_1s_campaign_alone(tmp_path):
    _, res = of(whole(tmp_path), blocks=())
    assert len(rows(res, "second_list")) == 9 and counted(res) == {"0": 26, "0.5": 9, "none": 65 + 260 + 156 + 8 + 13}
    of_n, _, of_one = rows(res, "intervals_of_describe")
    assert of_n["note"] == "the part of 7.5's N that analysis/describe.py prints, and not N; T7.2 adds the others" and "in each" in of_one["note"], "D49"


def test_every_row_with_a_models_score_says_that_the_fallbacks_are_not_counted_again(campaign):
    _, c, res = campaign
    assert {r["not_yet"] for name in ("per_arm", "per_world") for r in rows(res, name) if r["arm"].startswith("llm")} == {NOT_YET}
    assert {r["not_yet"] for name in ("per_arm", "per_world") for r in rows(res, name) if not r["arm"].startswith("llm")} == {""}
    confirmatory = {r["comparison"]: r.get("not_yet", "") for r in A.tables_of(res, c)["confirmatory"]}
    assert confirmatory == {"verdict": "", "C2.1": "", "C2.2": "", "C1 llm-A": NOT_YET}


def runs_of(lab, seq):
    return next(e for e in lab.events if e["seq"] == seq)["data"]["text"]


def test_the_recount_of_each_campaign_with_models(tmp_path):
    """Section 20 and event 3644: T4.9 reads API logs, so the sft- arms wait for a recount of their own."""
    def named(lab, arms, actor="integrity-auditor"):
        runs = {e["data"]["arm"]: e["data"]["run_id"] for e in lab.events if e["type"] == "run_start"}
        return lab.note(f"Fallback days counted again: {', '.join(runs[a] for a in arms)}.", actor)["seq"]
    models, small, early = ("llm-A", "llm-A-practice"), ("sft-small", "sft-base"), []
    lab = whole(tmp_path, tier2(), small_models(), later=lambda lab: early.append(named(lab, models)))
    right, one, another, own = named(lab, models), named(lab, models[:1]), named(lab, models, "run-operator"), named(lab, small)
    of_sft = NOT_YET.replace("T4.9", "the recount of sft-v1")
    c, res = of(lab, ("H2", "H1", "H5"), (2,))
    assert {r["comparison"]: r.get("not_yet", "") for r in A.tables_of(res, c)["confirmatory"] if r["comparison"] != "verdict"} == {
        "C2.1": "", "C2.2": "", "C1 llm-A": NOT_YET, "C5.1": of_sft, "C5.2 llm-A": NOT_YET.replace("T4.9", "T4.9 and the recount of sft-v1")}
    assert {r["arm"]: r["not_yet"] for r in rows(res, "per_arm", on="P_LLM") if r["not_yet"]} == dict.fromkeys(models, NOT_YET) | dict.fromkeys(small, of_sft)
    assert {r["arm"]: r["mark"] for r in rows(res, "metrics", metric="notes cut short")} == {
        a: f"not yet counted again ({'T4.9' if a in models else 'the recount of sft-v1'})" for a in (*models, *small)}

    def told(**entries):
        now = replace(c, log=replace(c.log, config=c.log.config | {"recount_models": {k.replace("_", "-"): v for k, v in entries.items()}}))
        return now, [A.not_yet(now, *arms) for arms in (("llm-A",), ("ppo", "sft-base"), ("sft-small", "llm-A"), ("ppo", "pto"))]
    now, words = told(llm_v1=right)
    assert words == ["", of_sft, of_sft, ""]
    assert next(r["mean"] for r in D.metrics(now, ("llm-A",), PAIRS, set()) if r["metric"] == "notes cut short") == "0.000"
    assert told(llm_v1=right, sft_v1=own)[1] == [""] * 4
    for entry, why in ((early[0], "is older than the closing note of its block"), (one, "does not name"), (another, "is no note of the integrity-auditor")):
        with pytest.raises(R.Refused, match=f"recount of llm-v1: {entry} {why}"):
            told(llm_v1=entry)
        then = replace(c, log=replace(c.log, first=True, config=c.log.config | {"recount_models": {"llm-v1": entry}}))
        assert A.not_yet(then, "llm-A") == NOT_YET, "section 16"
    alone = replace(now, records={k: r for k, r in now.records.items() if k[0] != "llm-A-practice"})
    alone.log.config["recount_models"] = {"llm-v1": one}
    assert A.not_yet(alone, "llm-A") == "", "an arm without an episode has no run to name"
    elsewhere = replace(alone, log=replace(alone.log, listed=alone.log.listed | {k: (5, 0, "") for k, r in now.records.items() if k[0] == "llm-A" and r["run_id"] in runs_of(lab, one)}))
    with pytest.raises(R.Refused, match="does not name"):
        A.not_yet(elsewhere, "llm-A")
    lab.close(3)
    log = checked(lab, ("H2", "H1"), (2,)).log
    assert not log.first and R.at_first_closing(log, (1, 2, 3)).first


def test_the_tables_on_both_sets_of_pairs(campaign):
    """D37: the tables on P_LLM have every arm, on the same pairs."""
    _, _, res = campaign
    tier1, models = ["naive", "heuristic", "pto", "ppo", "pac-A", "oracle", "hindsight"], ["llm-A", "llm-A-practice"]
    for name in ("per_arm", "metrics", "price_labels", "profile", "per_world"):
        found = {where: list(dict.fromkeys(r["arm"] for r in rows(res, name, on=where))) for where in ("P_test", "P_LLM")}
        assert found == {"P_test": tier1, "P_LLM": tier1 + models}, name
        assert {(r["on"], r["of_pairs"], r["which"]) for r in rows(res, name)} == {("P_test", 8, ""), ("P_LLM", 8, "on the pairs that the model arms played")}
        assert {r["warning"] for r in rows(res, name) if "mark" not in r} == {D.warning(PAIRS)}, name
    first = {(r["on"], r["arm"]): r["iqm"] for r in rows(res, "per_world", level="world", name=W1)}
    assert (first["P_test", "heuristic"], first["P_LLM", "heuristic"], first["P_LLM", "llm-A"]) == ("0.485", "0.485", "0.185")
    captions = said(res, where="caption")
    assert any("at each grid point" in x and "not for the whole curve" in x for x in captions) and any("no other store" in x for x in captions)


def test_the_two_sets_for_the_other_module(campaign):
    """The same arms and pairs as in the tables, from closed blocks alone."""
    _, c, res = campaign
    for where, arms, pairs in D.sets(c):
        assert [r["arm"] for r in rows(res, "price_labels", on=where)] == arms and pairs == PAIRS
    assert [where for where, _, _ in D.sets(c)] == ["P_test", "P_LLM"]
    for block, left in ((1, []), (2, ["P_test", "P_LLM"]), (3, ["P_test"])):
        found = D.sets(replace(c, closed=c.closed | {block: "it is open"}))
        assert [where for where, _, _ in found] == left and all(("pac-A" in arms) == (block != 2) for _, arms, _ in found)


@pytest.mark.parametrize("close", [(6,), ()], ids=["block 6 is closed", "block 6 is open"])
def test_an_arm_of_an_open_block_is_in_no_set(tmp_path, close):
    part = small_models()
    part.blocks = close
    f, c = D.Found(set()), checked(whole(tmp_path, part), ("H2",), (3, 6))
    D.per_set(c, f)
    there = {r["arm"] for r in f.tables["per_arm"] if r["on"] == "P_LLM"}
    assert "llm-A" in there and there & {"sft-small", "sft-base"} == ({"sft-small", "sft-base"} if close else set())
    assert ("7.3 and S6 on P_LLM" in [r["what"] for r in f.tables["waits"]]) == (not close), "the pac- arms wait in both, for block 2"


def test_the_planner_that_is_kept_to_list_prices(tmp_path):
    _, res = of(whole(tmp_path, tier2(), oracle_list()))
    found = second(res)
    assert [(found[m, "oracle-list"]["difference"], found[m, "oracle-list"]["difference_95"]) for m in ("llm-A", "llm-A-practice")] == [
        ("-0.635", "-0.657 to -0.613"), ("-0.535", "-0.557 to -0.513")]
    assert len(found) == 22 and (counted(res)["0"], counted(res)["0.5"]) == (65, 22)
    assert found["llm-A", "oracle-list"]["second_is"] == "a reference policy that knows the true parameters"


@pytest.mark.parametrize("what, arm", [("above_bound", "hindsight"), ("fallback", "oracle")])
def test_rows_that_a_decision_takes_away(tmp_path, what, arm):
    """Section 14 (E26) and section 11 (D34)."""
    beaten = {(103, W1): lambda lab: lab.run("ppo", W1, tseed=103, change=put(profit=lambda i, k: 250.1 if i == 2 else 168.5))}
    lab = whole(tmp_path, tier2(), swap=beaten if what == "above_bound" else {})
    d = lab.decision("Constructed.")
    lab.config |= {"above_bound": {f"ppo/{W1}/2/103": d}} if what == "above_bound" else {"fallback": d}
    _, res = of(lab)
    for m in ("llm-A", "llm-A-practice"):
        r = second(res)[m, arm]
        assert r["says"] == f"not available ({d})" and not {"difference", "pairs", "difference_of_iqms"} & r.keys()
    assert (counted(res)["0"], counted(res)["0.5"]) == (53, 18)
    row = next(r for r in rows(res, "per_arm", on="P_test") if r["arm"] == arm)
    assert row == {"on": "P_test", "of_pairs": 8, "which": "", "arm": arm, "mark": f"not available ({d})"}
    others = {r["mean_NS_h"] for r in rows(res, "per_arm") if r["arm"] != arm}
    assert (others == {f"not available ({d})"}) == (what == "above_bound")
    if what == "fallback":
        assert next(r for r in rows(res, "per_arm", on="P_test") if r["arm"] == "hindsight")["iqm"] == "1.000"


def test_a_part_of_a_block_that_was_not_read_waits(campaign):
    lab, _, _ = campaign
    _, res = of(lab, blocks=())
    pac = {k for k in SECOND if "pac-A" in k}
    assert len(pac) == 5 and second(res).keys() == (SECOND | LISTED).keys() - pac
    assert {r["arm"] for name in ("per_arm", "metrics", "per_world") for r in rows(res, name)} == {"naive", "heuristic", "pto", "ppo", "oracle", "hindsight", "llm-A", "llm-A-practice"}
    waits = {r["what"]: r["why"] for r in rows(res, "waits")}
    assert {f"{SECOND[k][0]}: {k[0]} against {k[1]}" for k in pac} <= waits.keys()
    assert {waits[f"{SECOND[k][0]}: {k[0]} against {k[1]}"] for k in pac} == {"block 2 was not read"}


def test_an_arm_of_s1_or_s2_that_no_list_has(campaign, tmp_path):
    """D47: S3 loses the same arm (event 4219). In section 1's campaign alone pac-A is on block 2's list, so it waits under the names of its comparisons."""
    def missing(c):
        f = D.Found(set())
        D.seconds(A.results(c, ("H2", "H1")), c, f)
        return {r["what"]: r["why"] for r in f.tables.get("waits", []) if "against" not in r["what"]}
    _, c, _ = campaign
    assert missing(c) == {"S1, S3: pac-B": "no episode of it is on block 2's list"}
    without = replace(c, log=replace(c.log, lines={b: x for b, x in c.log.lines.items() if b != 2}))
    assert missing(without) == dict.fromkeys(("S1, S2, S3: pac-A", "S1, S3: pac-B"), "block 2 has no list yet")
    alone = checked(whole(tmp_path), ("H2", "H1"), ())
    assert missing(alone) == {"S1, S3: pac-B": "no episode of it is on block 2's list", "S2, S3: llm-A-practice": "no episode of it is on block 3's list"}


def test_a_comparison_of_the_confirmatory_list_never_stands_under_s3(tmp_path):
    """D14: also where this run does not compute H3. With pac-B, S1 has eight comparisons."""
    def second_kind(lab):
        for w, s in PAIRS:
            lab.line(2, "pac-B", w, (s,), campaign="tier1-v1")
    lab = whole(tmp_path, tier2(), part(second_kind))
    lab.config["h3"] = ["C3.1", "C3.2"]
    found = [(x.lists, x.first, x.second) for x in D.comparisons(checked(lab, ("H2", "H1"), (2,)))]
    assert [x[1:] for x in found if x[0].startswith("S1")] == [("pac-A", "ppo"), ("pac-A", "heuristic"), ("heuristic", "pto"), ("pto", "pac-A"), ("pac-B", "ppo"),
                                                               ("pac-B", "heuristic"), ("pto", "pac-B"), ("pac-A", "pac-B")]
    assert ("S3", "llm-A", "pac-A") not in found and ("S3", "llm-A", "pac-B") in found and ("S3", "llm-A-practice", "pac-A") in found
    assert not any({"ppo", "llm-A"} == {*x[1:]} or {"llm-A", "llm-A-practice"} == {*x[1:]} for x in found)


# ------------------------------------------------------------------------------------------------------- 6. S6
def metric(name, arm="heuristic", profit=150.0, **fields):
    return next(r for r in D.metrics(light({arm: {"profit": profit} | OPERATIONS | fields}), (arm,), PAIRS, set()) if r["metric"] == name)


def test_the_metrics():
    for name, value in (("fill rate", "0.900"), ("stockout share", "0.050"), ("spoilage share", "0.050"), ("price changes per SKU-week", "0.700"), ("profit", "150.0"),
                        ("NS_h", "0.333")):
        r = metric(name)
        assert (r["pairs"], r["undefined"], r["iqm"], r["mean"]) == (8, "", value, value), name
        assert r["iqm_95"] == r["mean_95"] == f"{value} to {value}" and r["warning"] == D.warning(PAIRS)
    odd = metric("fill rate", sales_units=lambda i, k: 900 if i else 500)
    assert (odd["mean"], odd["iqm"]) == ("0.850", "0.900")
    nothing = metric("spoilage share", received_units=lambda i, k: 1000 if i else 0, spoiled_units=lambda i, k: 50 if i else 0)
    assert (nothing["pairs"], nothing["undefined"], nothing["mean"]) == (7, "1 episode undefined", "0.050"), "D20"
    c = light({"heuristic": {"profit": 100.0} | OPERATIONS, "hindsight": {"hindsight_bound": lambda i, k: 250.0 if i else 100.0}})
    found = {r["metric"]: (r["pairs"], r["undefined"]) for r in D.metrics(c, ("heuristic",), PAIRS, set())}
    assert (found["NS_h"], found["fill rate"]) == ((7, ""), (8, "")), "D6 and D20"


def test_a_metric_of_the_policies_is_averaged_over_the_training_seeds_first():
    r = metric("spoilage share", "ppo", received_units=1, spoiled_units=lambda i, k: k - 100)
    assert (r["mean"], r["iqm"], [r[str(k)] for k in C.PPO]) == ("4.500", "4.500", [f"{k}.000" for k in range(10)])
    r = metric("spoilage share", "ppo", received_units=lambda i, k: 0 if (i, k) == (0, 100) else 1, spoiled_units=lambda i, k: k - 100)
    assert (r["mean"], r["iqm"], r["pairs"], r["undefined"]) == (A.num(4.5625), "4.500", 8, "1 episode undefined"), "D2"


def test_a_models_counts_wait_for_the_second_count():
    c = light({"llm-A": {"profit": 120.0, "fallback_days_parse": 3, "api_calls": 180, "order_qmax_setdowns": 2, "notes_truncations": 1} | OPERATIONS})
    found = {r["metric"]: r for r in D.metrics(c, ("llm-A",), PAIRS, set())}
    for name in ("fallback days, unreadable answer", "notes cut short", "orders set down to Q_max"):
        assert found[name] == {"arm": "llm-A", "metric": name, "mark": "not yet counted again (T4.9)"}
    assert found["API calls"]["mean"] == "180.0" and found["fill rate"]["not_yet"] == NOT_YET
    assert "API calls" not in {r["metric"] for r in D.metrics(light(ARMS), ("pto",), PAIRS, set())}


def test_the_price_label():
    changes, above = {0: 2.1, 2: 2.0}, {1: 2251, 2: 2250}
    plain = {"profit": 150.0, "sku_days": 9000}
    c = light({"heuristic": plain | {"median_sku_price_changes_per_week": lambda i, k: changes.get(i, 0.0), "above_list_sku_days": lambda i, k: above.get(i, 0)},
               "ppo": plain | {"median_sku_price_changes_per_week": lambda i, k: 3.0 if k < 105 else 0.0, "above_list_sku_days": 0}})
    def labels():
        return {r["arm"]: r for r in D.price_labels(c, ("heuristic", "ppo", "pto"), PAIRS, set())}
    found = labels()
    assert [found["heuristic"][x] for x in ("episodes", "labelled", "share", "by_price_changes", "by_share_above_list")] == [8, 2, "0.250", 1, 1]
    assert [found["ppo"][x] for x in ("episodes", "labelled", "share", "share_95")] == [80, 40, "0.500", "0.200 to 0.800"]
    assert [found["pto"][x] for x in ("episodes", "labelled", "share", "share_95")] == [0, 0, "", ""]
    del c.records["ppo", W1, 0, 109]
    lost = labels()["ppo"]
    assert (lost["episodes"], lost["labelled"], lost["share"], lost["100"], lost["109"]) == (79, 40, "0.506", "1.000", "0.000"), "of its episodes (5.5), and not 0.507"


# ------------------------------------------------------------------------------------------------- 12. small gaps
@pytest.mark.parametrize("gaps, listed", [((100, 100, 100, 9), True), ((100, 100, 100, 10), False), ((100, 100, 100, 0), False), ((100, 100, -5, 7), False)])
def test_small_gaps(gaps, listed):
    c = light(ARMS | {"oracle": lambda i, k: 100.0 + ([*gaps] + [100] * 4)[i]})
    played = {"naive": "0.000", "oracle": "1.000", "hindsight": "16.667", "heuristic": "5.222", "pto": "4.111", "ppo": "7.778"}
    assert sorted(D.small_gaps(c, PAIRS, set()), key=lambda r: r["arm"]) == [
        {"pair": f"{W1}/3", "D": "9.0", "median_D": "100.0", "arm": arm, "NS": x, "not_yet": ""} for arm, x in sorted(played.items()) if listed]
    assert [r["pair"] for r in D.without_a_gap(c, PAIRS, set())] == [f"{W1}/{i}" for i, x in enumerate(gaps) if x <= 0]
    levels = np.array([[*gaps, 100, 100, 100, 100], [100] * 8]).T
    assert D.small(levels, PAIRS).tolist() == [[listed and i == 3, False] for i in range(8)], "each level for itself"


@pytest.mark.parametrize("config, gone, middle, score", [({"above_bound": {f"ppo/{W1}/2/103": "D-0901"}}, "hindsight", "100.0", "1.000"),
                                                         ({"fallback": "D-0901"}, "oracle", "150.0", "1.000")], ids=["above the bound", "the fallback"])
def test_the_small_gaps_of_an_arm_that_is_not_available(config, gone, middle, score):
    """D34 and E26: it keeps its row, which says so and gives no claim."""
    c = A.fallback(light(ARMS | {"oracle": lambda i, k: 109.0 if i == 3 else 200.0, "hindsight": {"hindsight_bound": lambda i, k: 109.0 if i == 3 else 250.0}}, **config))
    rows = D.small_gaps(c, PAIRS, set())
    found, pair = {r["arm"]: r for r in rows}, {"pair": f"{W1}/3", "D": "9.0", "median_D": middle}
    assert found.keys() == {*ARMS, "naive", "oracle", "hindsight"} and len(rows) == 6
    assert found.pop(gone) == pair | {"arm": gone, "mark": "not available (D-0901)"}
    assert found["naive"] == pair | {"arm": "naive", "NS": "0.000", "not_yet": ""} and found[{"hindsight": "oracle", "oracle": "hindsight"}[gone]]["NS"] == score
    claims = D.claims_of({"small_gaps": rows})
    assert not any(gone in key for key in claims) and all(f"small_gaps.{arm}.{W1}/3.NS" in claims for arm in found)


def test_an_arm_that_lost_the_episode_has_no_small_gap():
    c = light(ARMS | {"oracle": lambda i, k: 109.0 if i == 3 else 200.0, "pto": lambda i, k: None if i == 3 else 140.0 - i})
    assert {r["arm"] for r in D.small_gaps(c, PAIRS, set())} == {*ARMS, "naive", "oracle", "hindsight"} - {"pto"}
