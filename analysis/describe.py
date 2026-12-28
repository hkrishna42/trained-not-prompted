"""The descriptive and secondary analyses that read whole episodes: protocol 7.3, 7.4's second list, 7.5's S1 to S3 and S6 with its count of intervals, and
5.4's small gaps. analysis/confirm.py's main calls add(res, c) in the run that makes the confirmatory tests.

The expected answers are in docs/review_responses/T3.7d-expected.md, and "D n" is a row of its section 17. Which episodes count is analysis/records.py's.
Every test and interval of 7.2, and the resamples of 7.3, are analysis/confirm.py's.

A function that reads records takes `c`, the checked records, and `used`, the set into which it puts the runs that it read."""
import math
from collections import Counter
from typing import NamedTuple

import numpy as np

from analysis import confirm as A
from analysis import records as R

ARMS = ("naive", "heuristic", "pto", "ppo", "pac-A", "pac-B")  # the arms that call no model and know no true parameter
KNOWS = "a reference policy that knows the true parameters"
REFERENCES = {"oracle": KNOWS, "oracle-list": KNOWS, "hindsight": "a bound and no policy"}  # D13
S1 = (("pac-A", "ppo"), ("pac-A", "heuristic"), ("heuristic", "pto"), ("pto", "pac-A"), ("pac-B", "ppo"), ("pac-B", "heuristic"), ("pto", "pac-B"), ("pac-A", "pac-B"))
S2 = (("pac-A", "ppo"), ("pac-A", "heuristic"), ("llm-A-practice", "ppo"), ("llm-A-practice", "heuristic"))
MODELS = (3, 6)  # 10.3: the blocks of the arms that call a model on P_LLM
CAPTIONS = {
    "profile": "The bands are 95% bootstrap intervals at each grid point of 0.01, and not for the whole curve. A grid point without a row has the share and the band of "
               "the one before it.",
    "per_world": "A store's interval covers its seeds and worlds here, and no other store."}


# ---------------------------------------------------------------------------------------------- 7.3, the bootstrap
def over_seeds(values, drawn):
    """Each pair's mean over the training seeds that a resample drew, resamples by pairs; NaN where none of them has a value."""
    there = ~np.isnan(values)
    with np.errstate(invalid="ignore"):
        return ((np.where(there, values, 0.0) @ drawn) / (there @ drawn)).T


def middles(x):
    """The mean, the interquartile mean and the median of each row, a missing value left out; NaN for a row without any."""
    x = np.sort(x, 1)  # the missing ones go to the end
    n, row = (~np.isnan(x)).sum(1), np.arange(len(x))
    upto = np.concatenate([np.zeros((len(x), 1)), np.nan_to_num(x).cumsum(1)], 1)
    with np.errstate(invalid="ignore"):
        return {name: (upto[row, n - off] - upto[row, off]) / (n - 2 * off)
                for name, off in (("mean", 0 * n), ("iqm", n // 4), ("median", np.maximum(n - 1, 0) // 2))}


def interval(values):
    """The 95% percentile interval of a statistic over the resamples. One without a value is left out."""
    left = values[~np.isnan(values)]
    return A.quantiles(left) if len(left) else None


def summary(values, pairs):
    """7.3: the mean, the interquartile mean and the median over the pairs, each with its bootstrap interval, not rounded. values: pairs, or pairs by
    training seeds, NaN where there is none. The resamples draw from all of these pairs (D6)."""
    values = np.asarray(values, float)
    if np.isnan(values).all():  # also without any pair
        return {"pairs": 0} | dict.fromkeys(("mean", "mean_95", "iqm", "iqm_95", "median", "median_95"))
    values = values.reshape(len(pairs), -1)
    drawn, seeds = A.draws(tuple(w for w, _ in pairs), values.shape[1])
    own = over_seeds(values, np.ones((values.shape[1], 1)))
    one, many = middles(own), middles(np.take_along_axis(over_seeds(values, seeds), drawn, 1))
    return {"pairs": int((~np.isnan(own)).sum())} | {k: v for name in one for k, v in ((name, float(one[name][0])), (f"{name}_95", interval(many[name])))}


def ratio(top, under, pairs):
    """A ratio of sums over the pairs, and its bootstrap interval (13.5)."""
    top, under = np.asarray(top, float), np.asarray(under, float)
    drawn, _ = A.draws(tuple(w for w, _ in pairs), 1)
    return float(top.sum() / under.sum()), interval(top[drawn].sum(1) / under[drawn].sum(1))


def warning(pairs, dev=False):
    """7.3's warning for a bootstrap interval on few seeds per world, by the seeds planned (D11), and what it leaves open on development worlds."""
    per_world = Counter(w for w, _ in pairs)
    n = min(per_world.values())
    words = {1: "With one seed per world these intervals carry no evaluation-seed variance.",
             2: "With two seeds per world these intervals are too narrow (roughly 83% coverage, an analytic approximation)."}.get(n, "" if n > 5 else (
                 f"With {n} evaluation seeds per world, the within-world variance is understated by a factor of about {1 - 1 / n:.2f}, so this interval is too narrow."))
    return " ".join(filter(None, (words, dev and f"It also conditions on the {len(per_world)} development worlds and says nothing about other stores.")))


# --------------------------------------------------------------------------------------- reading the checked records
def training_seeds(arm):
    return R.PPO_SEEDS if arm == "ppo" else (None,)


def read(c, arm, pairs, used, what="profit"):
    """A value of each of the arm's episodes, pairs by training seeds, NaN where there is none. what: a field of the record, or a function of it that gives
    None where it is not defined. hindsight's profit is its bound, never that of its own episode (5.4, D24)."""
    what = "hindsight_bound" if (arm, what) == ("hindsight", "profit") else what
    found = [[c.records.get((arm, *pair, k)) for k in training_seeds(arm)] for pair in pairs]
    used.update(r["run_id"] for row in found for r in row if r)
    values = [[None if r is None else what(r) if callable(what) else r[what] for r in row] for row in found]
    return np.array([[np.nan if v is None else v for v in row] for row in values], float).reshape(len(pairs), len(training_seeds(arm)))


def completed(c, arm, pairs):
    return sum((arm, *pair, k) in c.records for pair in pairs for k in training_seeds(arm))


def own_errors(c, arm, pairs):
    n = sum(c.missing.get((arm, *pair, k), ("",))[0] == A.OWN for pair in pairs for k in training_seeds(arm))
    return f"{n} episode{'' if n == 1 else 's'} lost to its own errors" if n else ""


def gaps(c, pairs, used, top="oracle"):
    """D on each pair, or D_h with top="hindsight"; NaN where an anchor has no episode."""
    return (read(c, top, pairs, used) - read(c, "naive", pairs, used))[:, 0]


def with_a_gap(c, pairs, used, top="oracle"):
    """The pairs on which a score exists. The resamples of every arm draw from these (D6)."""
    return [p for p, gap in zip(pairs, gaps(c, pairs, used, top), strict=True) if gap > 0]


def without_a_gap(c, pairs, used):
    """5.4: the pairs that are in no NS, each reason in 7.1's words."""
    top = "hindsight" if c.log.config.get("fallback") else "oracle"
    out = []
    for p, gap in zip(pairs, gaps(c, pairs, used), strict=True):
        why = [f"no episode of {arm}" for arm in ("naive", top) if (arm, *p, None) not in c.records] or (["D is 0 or less"] if gap <= 0 else [])
        out += [{"pair": f"{p[0]}/{p[1]}", "reason": x} for x in why]
    return out


def ns(c, arm, pairs, used, top="oracle"):
    """NS, or NS_h with top="hindsight", pairs by training seeds; NaN where it is not defined (5.4)."""
    gap = gaps(c, pairs, used, top)[:, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(gap > 0, (read(c, arm, pairs, used) - read(c, "naive", pairs, used)) / gap, np.nan)


def middle_gap(gap, pairs):
    """The median D of each pair's world, over that world's pairs with a known D (D17). gap: pairs, or pairs by levels, each level for itself."""
    worlds, out = np.array([w for w, _ in pairs]), np.full(np.shape(gap), np.nan)
    for w in dict.fromkeys(worlds):
        own = gap[worlds == w]
        known = ~np.isnan(own).all(0)
        out[worlds == w] = np.where(known, np.nanmedian(np.where(known, own, 0.0), 0), np.nan)
    return out


def small(gap, pairs):
    """5.4: whether D is above zero and below a tenth of the median D of the pair's world."""
    return (gap > 0) & (gap < 0.1 * middle_gap(gap, pairs))


def small_gaps(c, pairs, used):
    """5.4: the pairs with a small gap, with every arm's NS. They stay in every analysis."""
    gap = gaps(c, pairs, used)
    middle, out = middle_gap(gap, pairs), []
    for i in np.flatnonzero(small(gap, pairs)):
        arms = dict.fromkeys(k[0] for k in c.records if k[1:3] == pairs[i])
        out.append({"pair": "/".join(map(str, pairs[i])), "D": A.num(gap[i], 1), "median_D": A.num(middle[i], 1)} | {
            arm: A.num(np.nanmean(ns(c, arm, [pairs[i]], used))) for arm in arms if not A.not_available(c, arm)})
    return out


# ------------------------------------------------------------------------------------------------- 7.3, per arm
def figures(s, *names, digits=3, end=""):
    """A summary's figures and their intervals as the paper prints them."""
    return {k: v for name in names for k, v in ((f"{name}{end}", "" if s[name] is None else A.num(s[name], digits)),
                                                (f"{name}{end}_95", "" if s[name] is None else A.span(s[f"{name}_95"], digits)))}


def by_training_seed(values, digits=3):
    """7.6: the ten values of the trained policies, each over the pairs that it has."""
    if values.shape[1] == 1:
        return {}
    return {str(k): "" if np.isnan(v).all() else A.num(np.nanmean(v), digits) for k, v in zip(R.PPO_SEEDS, values.T, strict=False)}  # a test may have two


def per_arm(c, arms, pairs, used, dev=False):
    """7.3: each arm's NS over these pairs, and its mean NS_h and raw profit."""
    out = []
    for arm in arms:
        if gone := A.not_available(c, arm):
            out.append({"arm": arm, "mark": gone})
            continue
        some, wide = with_a_gap(c, pairs, used), with_a_gap(c, pairs, used, "hindsight")
        values, no_bound = ns(c, arm, some, used), A.no_bound(c)
        score, profit = summary(values, some), summary(read(c, arm, pairs, used), pairs)
        out.append({"arm": arm, "pairs": score["pairs"], "episodes": completed(c, arm, pairs), **figures(score, "iqm", "mean", "median"),
                    **({"mean_NS_h": no_bound} if no_bound else figures(summary(ns(c, arm, wide, used, "hindsight"), wide), "mean", end="_NS_h")),
                    **figures(profit, "mean", digits=1, end="_profit"), "own_errors": own_errors(c, arm, pairs), "not_yet": A.not_yet(c, arm),
                    "warning": warning(pairs, dev), **by_training_seed(values)})
    return out


def store(world):
    """The store that a world was drawn from: its ID without the last two parts (env_spec 13, D16)."""
    return world.rsplit("-", 2)[0]


def per_world(c, arms, pairs, used):
    """7.3: the same for every world and every store."""
    return [{"level": level, "name": name} | r for level, of in (("world", str), ("store", store)) for name in dict.fromkeys(of(w) for w, _ in pairs)
            for r in per_arm(c, arms, [p for p in pairs if of(p[0]) == name], used)]


def profile(c, arms, pairs, used):
    """7.3's performance profile: the share of pairs with NS at or above each multiple of 0.01, over the range of all these arms (D15). A row stands where the
    share or its band changes, and at both ends."""
    some = with_a_gap(c, pairs, used)
    found = {arm: v for arm in arms if not A.not_available(c, arm) and not np.isnan(v := ns(c, arm, some, used)).all()}
    if not found:
        return []
    every, out = np.concatenate([over_seeds(v, np.ones((v.shape[1], 1)))[0] for v in found.values()]), []
    grid = np.arange(math.floor(100 * np.nanmin(every) + 1e-9), math.ceil(100 * np.nanmax(every) - 1e-9) + 1) / 100
    for arm, v in found.items():
        drawn, seeds = A.draws(tuple(w for w, _ in some), v.shape[1])
        one, many = over_seeds(v, np.ones((v.shape[1], 1))), np.take_along_axis(over_seeds(v, seeds), drawn, 1)
        below, last = np.searchsorted(np.sort(np.concatenate([one, many], None)), grid - A.TIE), None  # how many values lie below each grid point
        for i, tau in enumerate(grid):
            if i in (0, len(grid) - 1) or below[i] != below[i - 1]:
                with np.errstate(invalid="ignore"):
                    share, shares = ((x >= tau - A.TIE).sum(1) / (~np.isnan(x)).sum(1) for x in (one, many))
                row = {"share": A.num(share[0]), "share_95": A.span(interval(shares))}
                if row != last or i == len(grid) - 1:
                    out.append({"arm": arm, "tau": f"{tau:.2f}", **row})
                last = row
    return out


# ---------------------------------------------------------------------------------------------- 7.4, the second list
def paired(first, second, pairs):
    """The three figures of 7.4's second list that rest on the bootstrap. first, second: NS, pairs by training seeds. A pair that either arm lacks is left out,
    in each resample too (D6), and two values that differ by rounding alone are equal (D19)."""
    def of(one, two, drawn=None):
        x, y, size = over_seeds(first, one), over_seeds(second, two), over_seeds(np.abs(first), one) + over_seeds(np.abs(second), two)
        d = A.settled(x - y, size)
        parts = [np.where(np.isnan(d), np.nan, v) for v in (x, y, size, d, (d > 0) + 0.5 * (d == 0))]
        x, y, size, d, above = (middles(v if drawn is None else np.take_along_axis(v, drawn, 1)) for v in parts)
        return {"difference_of_iqms": A.settled(x["iqm"] - y["iqm"], size["mean"]), "iqm_of_differences": d["iqm"], "p_first_above": above["mean"]}
    worlds = tuple(w for w, _ in pairs)
    (drawn, one), (_, two) = (A.draws(worlds, v.shape[1]) for v in (first, second))
    est, many = of(*(np.ones((v.shape[1], 1)) for v in (first, second))), of(one, two, drawn)
    return {k: v for name in est for k, v in ((name, float(est[name][0])), (f"{name}_95", interval(many[name])))}


def side(ends):
    """The side of zero on which an interval lies: 1, -1, or 0 if it holds zero or ends there."""
    return 1 if ends[0] > 0 else -1 if ends[1] < 0 else 0


def says(o, data, more, own):
    """D3 and D10: what a row says of its intervals. o: 7.2's part of it; more: the bootstrap's. own: its 95% interval is that of its confirmatory test."""
    if o.ends[0] is None:
        return "too few pairs for a 95% interval"
    at = side(o.ends)
    front, lost = (data.a, o.up.lost) if at > 0 else (data.b, o.down.lost)
    after, words = side(o.own_ends[front]) if at and front in o.own_ends else at, f"the 95% interval {'excludes' if at else 'includes'} zero"
    if after != at:
        n = lost[front]
        words += f" on the episodes completed, and {'excludes it on the other side' if after else 'no longer does'} once " + A.WORDS["scored low"].format(
            episodes=A.episodes(n), arm=data.names.get(front, front), were="is" if n == 1 else "are")
    words += " (the interval of this comparison's own test, and none of the N secondary intervals)" if own else " (secondary, unadjusted, one of N secondary intervals)"
    for name, what in (("difference_of_iqms", "the difference of IQMs"), ("iqm_of_differences", "the IQM of the paired differences")):
        if (there := side(more[f"{name}_95"])) != at:
            words += f"; the interval of {what} {'lies on the other side of zero' if at and there else 'excludes zero' if there else 'includes zero'}"
    return words


def second_list(name, data, own=False):
    """7.4's second list for one comparison. name: the list that it stands on. own: its confirmatory test has a 95% interval, as H1's has, so that one is no
    secondary interval (D5). in_N: how many of the row's intervals 7.5's count takes."""
    o, row = A.outcome(data, A.POINTS), {"list": name, "first": data.a, "second": data.b}
    if not o.n:
        return row | {"pairs": 0, "says": "no pair left", "in_N": 0}
    some = A.defined(data)
    more = paired(*(((data.profit[arm][some, 0] - data.naive[some]) / (data.oracle - data.naive)[some]) for arm in (data.a, data.b)),
                  [p for p, there in zip(data.pairs, some, strict=True) if there])
    of_7_2 = [] if own else [o.ends, *o.own_ends.values()]
    row |= {"pairs": o.n, "difference": A.num(o.estimate), "difference_95": A.span(o.ends), "difference_own_errors": A.by_arm(o.own_estimates, A.num),
            "difference_95_own_errors": A.by_arm(o.own_ends, A.span), **figures(more, *(k for k in more if not k.endswith("_95"))),
            "says": says(o, data, more, own), "in_N": 2 + sum(e[0] is not None for e in of_7_2), "warning": warning(data.pairs)}
    if "ppo" in data.profit:
        first, second, _ = A.per_seed(data)
        row |= by_training_seed(A.by_seed(first[:, 0], second[:, 0]) if data.a == "ppo" else -A.by_seed(second[:, 0], first[:, 0]))
    return row


def on_list(c, *of):
    """The arms on the lists of these blocks with episodes in the free regime without shift, those without a model first."""
    there = dict.fromkeys(x["arm"] for b in of for x in c.log.lines.get(b, []) if any(e["base_world_id"] is None for e in x["episodes"]))
    return [a for a in (*ARMS, *REFERENCES) if a in there] + sorted(a for a in there if R.calls_model(a))


def shut(c, *of):
    """Why a part that reads these blocks is not computed (10.3), or ""."""
    for b in of:
        if b not in c.closed:
            return f"block {b} was not read"
        if c.closed[b]:
            return f"block {b} is not closed: {c.closed[b]}"
    return ""


class Comparison(NamedTuple):
    lists: str      # every list of 7.5 that names it
    first: str
    second: str
    pairs: list
    blocks: tuple   # what it reads


def comparisons(c):
    """7.5's S1 to S3 for the arms on this campaign's lists. A pair of arms on one set of pairs stands once, and one of the confirmatory list never, also where
    this run does not compute its family (D14)."""
    p_test, here, out = A.base_pairs(c, 1, (*ARMS, *REFERENCES)), on_list(c, 1, 2), []
    out += [Comparison("S1, S2" if x in S2 else "S1", *x, p_test, (1, *([2] if any(a.startswith("pac-") for a in x) else []))) for x in S1 if {*x} <= {*here}]
    confirmatory = [{"ppo", m} for m in c.log.config["h1"]] + [{*A.H3[n]} for n in c.log.config["h3"]]
    for b in MODELS:
        found = [(m, arm) for m in on_list(c, b) for arm in here if {m, arm} not in confirmatory]
        out += [Comparison("S2, S3" if x in S2 else "S3", *x, A.base_pairs(c, b, x[:1]), (1, *([2] if x[1].startswith("pac-") else []), b))
                for x in sorted(found, key=lambda x: x not in S2)]
    return out


def seconds(res, c, used, waits):
    """The rows of the second list: the confirmatory comparisons of this run, then S1 to S3 (D25)."""
    names = {arm: m["name"] for arm, m in c.log.config["models"].items()}
    out = [second_list(name, s.data, own=s.alpha == A.POINTS) for name, s in res.studies.items()]
    for x in comparisons(c):
        if why := shut(c, *x.blocks):
            waits.append({"what": f"{x.lists}: {x.first} against {x.second}", "why": why})
        elif gone := A.not_available(c, x.second):
            out.append({"list": x.lists, "first": x.first, "second": x.second, "says": gone, "in_N": 0})
        else:
            A.as_designed(f"{x.lists}, {x.first} against {x.second},", x.pairs, A.TEST_WORLDS * A.TEST_SEEDS if x.lists.startswith("S1") else c.log.config.get("p_llm"))
            out.append(second_list(x.lists, A.gather(c, x.first, x.second, x.pairs, {0.0: {w: w for w, _ in x.pairs}}, used, names)))
    return [r | {"second_is": REFERENCES.get(r["second"], ""), "not_yet": A.not_yet(c, r["first"], r["second"])} for r in out]


def count(tables):
    """7.5's count of the intervals that these tables print. N is the number of those whose null value is zero. A run that reads the same blocks again prints the
    same rows, and T7.2 counts each once."""
    rows = [r for name, found in tables.items() if name != "profile" for r in found]
    of_one = sum(bool(v) for r in rows if "in_N" not in r for k, v in r.items() if k.endswith("_95"))
    return [{"null_value": "0", "intervals": sum(r.get("in_N", 0) for r in rows), "note": "N of 7.5"},
            {"null_value": "0.5", "intervals": sum(bool(r.get("p_first_above_95")) for r in rows), "note": "of P(first > second); not in N (D5)"},
            {"null_value": "none", "intervals": of_one, "note": "they describe one arm; not in N. The bands of the profile are not counted"}]


# --------------------------------------------------------------------------------------------- S6: 5.5's metrics
def share(top, under, times=1):
    """A share whose denominator is 0 is not defined (D20)."""
    return lambda r: times * r[top] / r[under] if r[under] else None


METRICS = {  # what is printed: (the field or how it comes out of the record, digits)
    "profit": ("profit", 1), "NS_h": (None, 3), "fill rate": (share("sales_units", "demand_units"), 3), "stockout share": (share("stockout_sku_days", "sku_days"), 3),
    "spoilage share": (share("spoiled_units", "received_units"), 3), "price changes per SKU-week": (share("price_change_sku_days", "sku_days", 7), 3),
    "peak stock value": ("peak_stock_value", 1), "mean stock value": ("mean_stock_value", 1), "price clips": ("price_clips", 1), "order clips": ("order_clips", 1)}
WAIT = {"fallback days, unreadable answer": ("fallback_days_parse", 3), "fallback days, refusal": ("fallback_days_refusal", 3),
        "fallback days, timeout": ("fallback_days_timeout", 3), "fallback days, transport": ("fallback_days_transport", 3),
        "fallback days, error in the arm": ("fallback_days_exception", 3), "SKU fields filled in": ("fallback_sku_fields", 3),
        "notes cut short": ("notes_truncations", 3), "orders set down to Q_max": ("order_qmax_setdowns", 3)}  # D32
CALLS = {"API calls": ("api_calls", 1), "input tokens": ("input_tokens", 1), "output tokens": ("output_tokens", 1), "cost in USD": ("cost_usd", 3)}


def metrics(c, arms, pairs, used):
    """5.5's metrics for each arm. For the trained policies each is averaged over the training seeds of a pair first, as NS is (D2)."""
    out = []
    for arm in arms:
        if gone := A.not_available(c, arm):
            out.append({"arm": arm, "mark": gone})
            continue
        for name, (what, digits) in (METRICS | (WAIT | CALLS if R.calls_model(arm) else {})).items():
            if (wait := name in WAIT and A.not_yet(c, arm)) or name == "NS_h" and A.no_bound(c):
                out.append({"arm": arm, "metric": name, "mark": "not yet counted again (T4.9)" if wait else A.no_bound(c)})
                continue
            some = pairs if what else with_a_gap(c, pairs, used, "hindsight")
            values = read(c, arm, pairs, used, what) if what else ns(c, arm, some, used, "hindsight")
            gone = completed(c, arm, some) - int((~np.isnan(values)).sum())
            s = summary(values, some)
            out.append({"arm": arm, "metric": name, "pairs": s["pairs"], "undefined": f"{gone} episode{'' if gone == 1 else 's'} undefined" if gone else "",
                        **figures(s, "iqm", "mean", digits=digits), "not_yet": A.not_yet(c, arm), "warning": warning(pairs), **by_training_seed(values, digits)})
        if R.calls_model(arm):
            out.append({"arm": arm, "metric": "served-model mismatches", "mark": "an episode with one leaves no record (10.4); the runs are in the table of retries"})
    return out


def price_labels(c, arms, pairs, used):
    """5.5: the share of each arm's episodes whose price path is implausible for a store. Both limits are strict."""
    out = []
    for arm in arms:
        if gone := A.not_available(c, arm):
            out.append({"arm": arm, "mark": gone})
            continue
        moves = read(c, arm, pairs, used, lambda r: r["median_sku_price_changes_per_week"] > 2)
        above = read(c, arm, pairs, used, lambda r: r["above_list_sku_days"] > 0.25 * r["sku_days"])
        either = np.where(np.isnan(moves), np.nan, (moves > 0) | (above > 0))
        s = summary(either, pairs)
        out.append({"arm": arm, "episodes": completed(c, arm, pairs), "labelled": int(np.nansum(either)), "by_price_changes": int(np.nansum(moves)),
                    "by_share_above_list": int(np.nansum(above)), **{k.replace("mean", "share"): v for k, v in figures(s, "mean").items()},
                    "not_yet": A.not_yet(c, arm), "warning": warning(pairs), **by_training_seed(either)})
    return out


# -------------------------------------------------------------------------------------------------- the one result
def add(res, c):
    """What this module puts into the result of confirm.py's run (section 16 of its page): tables, claims and sentences."""
    used, waits, mine = res.used, [], {}
    mine["second_list"] = seconds(res, c, used, waits)

    def on(where, name, rows):
        mine.setdefault(name, []).extend({"on": where} | r for r in rows)
    for where, of in (("P_test", (1,)), ("P_LLM", MODELS)):
        here = [b for b in of if not shut(c, b)]
        waits += [{"what": f"7.3 and S6 on {where}", "why": shut(c, b)} for b in of if b in c.log.lines and b not in here]
        if not here:
            continue
        pairs = sorted({p for b in here for p in A.base_pairs(c, b, on_list(c, b))})
        arms = [a for a in on_list(c, 1, 2, *here) if not a.startswith("pac-") or not shut(c, 2)]
        on(where, "per_arm", per_arm(c, arms, pairs, used))
        on(where, "per_world", per_world(c, [a for a in arms if R.calls_model(a) == (where == "P_LLM")], pairs, used))
        on(where, "profile", profile(c, arms, pairs, used))
        on(where, "metrics", metrics(c, arms, pairs, used))
        on(where, "price_labels", price_labels(c, arms, pairs, used))
        on(where, "pairs_without_a_gap", without_a_gap(c, pairs, used))
        on(where, "small_gaps", small_gaps(c, pairs, used))
    if 2 in c.log.lines and (why := shut(c, 2)):
        waits.append({"what": "7.3 and S6 of the arms pac-A and pac-B", "why": why})
    mine |= {"intervals": count(mine), "waits": waits}
    if both := mine.keys() & res.tables.keys():
        raise R.Refused(f"two modules make a table {min(both)}")
    res.tables |= mine
    res.sentences += [{"place": f"table {name}", "where": "caption", "text": text} for name, text in CAPTIONS.items() if mine.get(name)]
