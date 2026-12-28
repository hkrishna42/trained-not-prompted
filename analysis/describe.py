"""The descriptive and secondary analyses that read whole episodes: protocol 7.3, 7.4's second list, 7.5's S1 to S3 and S6 with its count of intervals, and
5.4's small gaps. analysis/confirm.py's main calls add(res, c) in the run that makes the confirmatory tests.

The expected answers are in docs/review_responses/T3.7d-expected.md, and "D n" is a row of its section 17. Which episodes count is analysis/records.py's.
Every test and interval of 7.2, and the resamples of 7.3, are analysis/confirm.py's.

A function that reads records takes `c`, the checked records, and `used`, the set into which it puts the runs that it read."""
import math
from collections import Counter
from dataclasses import dataclass, field, replace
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
S9_SEEDS, DEV_WORLDS, DEV_SEEDS = 5, 6, 5  # 7.5; 10.1, the evaluator's 30 pairs
CAPTIONS = {
    "costs": "The rank is among the arms that know no true parameter. It supports no claim.",
    "profile": "The bands are 95% bootstrap intervals at each grid point of 0.01, and not for the whole curve. A grid point without a row has the share and the band of "
               "the one before it.",
    "per_world": "A store's interval covers its seeds and worlds here, and no other store."}


@dataclass
class Found:
    """What a part of this module puts into the one result."""
    used: set                                       # the runs that it read
    tables: dict = field(default_factory=dict)
    sentences: list = field(default_factory=list)

    def put(self, name, rows, **where):
        if rows := [where | r for r in rows]:
            self.tables.setdefault(name, []).extend(rows)

    def say(self, place, *texts, where="results"):
        self.sentences += [{"place": place, "where": where, "text": text} for text in texts]

    def wait(self, what, why):
        self.put("waits", [{"what": what, "why": why}])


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


def as_drawn(e):
    """An episode on a world as it was drawn: the free regime, no shift and no variant."""
    return e["base_world_id"] is None


def on_list(c, *of, which=as_drawn):
    """The arms with such episodes on the lists of these blocks, those without a model first."""
    there = {x["arm"] for b in of for x in c.log.lines.get(b, []) if any(map(which, x["episodes"]))}
    return [a for a in (*ARMS, *REFERENCES) if a in there] + sorted(a for a in there if R.calls_model(a))


def pairs_of(c, of, which):
    """{pair: the pair of its base world} of such episodes on the lists of these blocks, in the order of the latter."""
    found = {(e["world_id"], e["eval_seed"]): (e["base_world_id"], e["eval_seed"]) for b in of for x in c.log.lines.get(b, []) for e in x["episodes"] if which(e)}
    return dict(sorted(found.items(), key=lambda x: x[1]))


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


def two_arms(c, x, used):
    """The second list's row of one secondary comparison. The names of the models are those that a sentence gives them."""
    names = {arm: m["name"] for arm, m in c.log.config["models"].items()}
    return second_list(x.lists, A.gather(c, x.first, x.second, x.pairs, {0.0: {w: w for w, _ in x.pairs}}, used, names))


def seconds(res, c, f):
    """The rows of the second list: the confirmatory comparisons of this run, then S1 to S3 (D25)."""
    out = [second_list(name, s.data, own=s.alpha == A.POINTS) for name, s in res.studies.items()]
    for x in comparisons(c):
        if why := shut(c, *x.blocks):
            f.wait(f"{x.lists}: {x.first} against {x.second}", why)
        elif gone := A.not_available(c, x.second):
            out.append({"list": x.lists, "first": x.first, "second": x.second, "says": gone, "in_N": 0})
        else:
            A.as_designed(f"{x.lists}, {x.first} against {x.second},", x.pairs, A.TEST_WORLDS * A.TEST_SEEDS if x.lists.startswith("S1") else c.log.config.get("p_llm"))
            out.append(two_arms(c, x, f.used))
    f.put("second_list", [r | {"second_is": REFERENCES.get(r["second"], ""), "not_yet": A.not_yet(c, r["first"], r["second"])} for r in out])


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
                out.append({"arm": arm, "metric": name, "mark": wait.partition(": ")[2] if wait else A.no_bound(c)})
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


def per_set(c, f):
    """7.3 and S6 on P_test and on P_LLM (D37)."""
    for where, of in (("P_test", (1,)), ("P_LLM", MODELS)):
        here = [b for b in of if not shut(c, b)]
        for b in of:
            if b in c.log.lines and b not in here:
                f.wait(f"7.3 and S6 on {where}", shut(c, b))
        if not here:
            continue
        pairs = sorted({p for b in here for p in A.base_pairs(c, b, on_list(c, b))})
        arms = [a for a in on_list(c, 1, 2, *here) if not a.startswith("pac-") or not shut(c, 2)]
        for name, table in (("per_arm", per_arm), ("per_world", per_world), ("profile", profile), ("metrics", metrics), ("price_labels", price_labels)):
            f.put(name, table(c, arms, pairs, f.used), on=where, of_pairs=len(pairs), which="" if where == "P_test" else "on the pairs that the model arms played")
        both_lists_of_gaps(c, pairs, f, where)
    if 2 in c.log.lines and (why := shut(c, 2)):
        f.wait("7.3 and S6 of the arms pac-A and pac-B", why)


def both_lists_of_gaps(c, pairs, f, where):
    f.put("pairs_without_a_gap", without_a_gap(c, pairs, f.used), on=where)
    f.put("small_gaps", small_gaps(c, pairs, f.used), on=where)


# --------------------------------------------------------------------------------- S8 and S9: one setting changed
S8 = (("ppo", "heuristic"), ("ppo", "pto"), *S1)  # D1
LABELS = {"P31": "holding rate 0.40 a year (0.25 without the change)", "P32": "order fee 1.00 USD for each order line (0.25 without the change)",
          "P42": "smallest perishable case 12 units (4 without the change)", "P45": "disposal rate 0.10 of the unit cost (0.00 without the change)"}  # event 3547
TOPS = {"P31": 0.40, "P32": 1.00, "P42": 12, "P45": 0.10}  # 7.5
COST = {"P31": "holding_cost", "P32": "order_cost", "P45": "disposal_cost"}  # what the variant changes in an episode's record, where no policy sees it
VARIANT = {"P31": "holding-rate", "P32": "order-fee", "P45": "disposal"}  # 7.5's names for them

CHOSEN = ("action_price", "action_order")
PLAYED = (*CHOSEN, "price_index", "price", "order_placed")  # the arrays that hold a price or an order
ARRAYS = (*PLAYED, "sales", "lost", "spoiled", "on_hand_end")  # 5.1: what a trajectory file has

HELD = {  # 8.6
    "first": "In this family the shift first shows in {inputs}, which the design fixes in every world the trained policies were trained and tuned on: {reason}. The trained "
             "policies hold those inputs at their fixed values (section 4.3), so they meet the shift only through its effect on the inputs they read.",
    "formula": "The tuned heuristic reads them by formula.",
    "last": "Part of any decline here is therefore built into the design."}
INPUTS = {  # D8: <inputs> and <reason>
    "S8": ("the pricing regime (`pricing_regime`)", "every world in training has the free pricing regime"),
    "P31": ("the holding rate (`holding_rate`)", "every world in training has the same holding rate"),
    "P32": ("the order fee (`order_fee`)", "every world in training has the same order fee"),
    "P45": ("the disposal rate (`disposal_rate`)", "disposal costs nothing in any world in training")}
BESIDE_HELD = {  # D8: prof-or's and prof-stats' sentences around 8.6's (events 3547, 3556, 3588 and 3644)
    "front": "This check changes one setting of the test worlds and shows it in the observation; the next sentences call that a family and a shift. A decline means that the "
             "trained policies' score less the tuned heuristic's is lower than without the change.",
    "S8": "The tuned heuristic does not read the pricing regime either. The simulator clips its prices by the same rule, and it was not retuned.",
    "S9": "This change reaches none of the inputs they read. On each pair the trained policies therefore price and order exactly as they do without it, and only their costs "
          "are counted again.",
    "under a decision": "This check changes one setting of the test worlds and shows it in the observation.",
    "fault": "In {n} of the {of} episodes compared, a trained policy did not price and order exactly as it does without this change, on {k} of the {K} SKU-days of {those}, "
             "although the design holds this input at its fixed value. The cause was a fault in {cause}. The figures are those of the frozen arm ({decision}). They do not show "
             "how a policy that cannot see the cost holds up, nor whether it adapts.",
    "count": "In {n} of the {of} episodes the count of days on which the held input differed from its fixed value was not the expected one, through a fault in {cause} "
             "({decision}).",
    "alike": "The trained policies still priced and ordered exactly as they do without this change.",
    "not said": "This cannot be said of the {variant} variant ({decision})."}
MEASURES = {  # 7.5
    "S8": "For the trained policies, S8 therefore measures how their scores hold up when the simulator clips the prices of a policy that cannot see the regime, not how they "
          "adapt to it.",
    "S9": "For the trained policies, those three variants therefore measure how robust a frozen policy that cannot see the cost is, not whether it adapts."}
CHECK_OF_S8 = ("In {n} of PPO's S8 episodes the held regime input did not register the constrained regime on every day, through a fault in {cause}; S8's comparisons are those of "
               "the frozen arm ({decision}).")  # 4.3
CAUSES = ("the feature map", "the runner")  # 4.3: the policies' side, where a decision can let the figures of the frozen arm through
WAITING = {
    "cause": "No figure is printed until a decision names the cause.", "S8": "No run without S8 is cited in the paper.", "counts": "not yet counted again (T3.10)",
    "world": "The world or the simulator is at fault, so no decision releases a figure, and new runs give them (10.6)."}


def on_held_inputs(name):
    """Section 10's paragraph on S8 or on a variant of S9."""
    inputs, reason = INPUTS[name]
    parts = [BESIDE_HELD["front"], HELD["first"].format(inputs=inputs, reason=reason), *([] if name == "S8" else [HELD["formula"]]), HELD["last"],
             BESIDE_HELD["S8" if name == "S8" else "S9"]]
    return " ".join(parts)


def constrained(e):
    return e["pricing_regime"] == "constrained"


def twins(c):
    """S8's pairs, each with the test pair whose twin it is."""
    return pairs_of(c, (1, 2), constrained)


def varied(c):
    """S9's pairs, {parameter: {pair: the same pair without the change}}, in the order of 7.5."""
    found = {param: pairs_of(c, (4,), lambda e, param=param: (e["variant"] or {}).get("param") == param) for param in ("P31", "P32", "P42", "P45")}
    return {param: pairs for param, pairs in found.items() if pairs}


def of_ppo(c, pairs):
    """The trained policies' completed episodes on these pairs."""
    return [k for pair in pairs for seed in R.PPO_SEEDS if (k := ("ppo", *pair, seed)) in c.records]


def released(c, part, faulty):
    """D35, D36 and D38: (the entry of the configuration's `held_fault` that lets the figures of a part through, or None; why the entry there does not).
    faulty: {episode: why no decision can release it, or ""}."""
    entry = c.log.config.get("held_fault", {}).get(part)
    if not entry:
        return None, ""
    d, named = entry["decision"], {*entry["episodes"]}
    c.log.decision(d)
    if idle := sorted(named - faulty.keys()):
        raise R.Refused(f"`held_fault` names {A.join(idle)} for {part}, and this run finds nothing wrong there (D36)")
    why = [f"{d} names {entry['cause']} as the cause, which releases nothing (10.6)."] if entry["cause"] not in CAUSES else []
    why += [f"{d} does not name {A.join(left)}."] if (left := sorted(faulty.keys() - named)) else []
    why += [f"{d} cannot release {x}: {reason}." for x, reason in sorted(faulty.items()) if reason and x in named]
    return (None, " ".join(why)) if why or not faulty else (entry, "")


def beside(c, rows, pairs, used, name):
    """Each arm's row with its NS on the same pairs without the change."""
    some = with_a_gap(c, pairs, used)

    def own(arm):
        s = summary(ns(c, arm, some, used), some)
        return {f"{name}_{k}": v for k, v in ({"pairs": s["pairs"]} | figures(s, "iqm", "mean")).items()}
    return [r if "mark" in r and "pairs" not in r else r | own(r["arm"]) for r in rows]


def regimes(c, f):
    """S8: each arm under the constrained regime, beside the same pairs in the free one, and every comparison among the five arms there."""
    pairs = twins(c)
    if not pairs:
        return
    arms, there = on_list(c, 1, 2, which=constrained), of_ppo(c, pairs)
    if why := shut(c, *(b for b in (1, 2) if any(constrained(e) for x in c.log.lines.get(b, []) for e in x["episodes"]))):
        return f.wait("S8", f"{why}. {WAITING['S8']}")
    if why := recounted(c, "S8"):
        return f.wait("S8", f"the held-input days of ppo's episodes there are {why}. {WAITING['S8']}")
    A.as_designed("S8", pairs, A.TEST_WORLDS * A.TEST_SEEDS)
    low = {R.show(k): "" for k in there if c.records[k]["held_input_days"] < c.records[k]["days_run"]}
    entry, why = released(c, "S8", low)
    if low and not entry:
        what = "has held-input days below its days" if len(low) == 1 else "have held-input days below their days"
        return f.wait("S8", " ".join(filter(None, (f"{len(low)} of ppo's {len(there)} episodes there {what}.", why, WAITING["cause"], WAITING["S8"]))))
    f.put("regimes", beside(c, per_arm(c, arms, [*pairs], f.used), [*pairs.values()], f.used, "free"))
    f.put("second_list", [two_arms(c, Comparison("S8", *x, [*pairs], ()), f.used) for x in S8 if {*x} <= {*arms}])
    both_lists_of_gaps(c, [*pairs], f, "S8")
    f.say("S8", on_held_inputs("S8"), MEASURES["S8"], *([CHECK_OF_S8.format(n=len(low), cause=entry["cause"], decision=entry["decision"])] if entry else []))


def compared(one, other):
    """D36 (d): (how an episode played beside the same one without the change, on how many SKU-days its price or its order differs). "same"; "play" if for
    each SKU that differs the action's own price or order differs on the first day on which anything does, so that the policies' side can be the cause;
    "other" if not; "lacks" if a file lacks an array."""
    if not {*ARRAYS} <= one.keys() & other.keys():
        return "lacks", 0

    def apart(names):  # two missing numbers are equal
        return np.any([(one[n] != other[n]) & ~((one[n] != one[n]) & (other[n] != other[n])) for n in names], 0)
    anything, chosen = apart(ARRAYS), apart(CHOSEN)
    skus = np.flatnonzero(anything.any(0))
    on_the_first_day = chosen[anything.argmax(0)[skus], skus]
    return "same" if not len(skus) else "play" if on_the_first_day.all() else "other", int(apart(PLAYED).sum())


def unmoved(c, param, pairs, f):
    """The check of the play (event 3556): each episode of the policies and of naive with one cost changed, against the same one without. The two trajectories
    have to be equal, and the profits to differ by that cost, to within 0.01 USD. {episode that differs: why no decision can release it, or ""}, and in words
    how many they are."""
    faulty, words = {}, []
    for arm in ("ppo", "naive"):
        row = {"variant": LABELS[param], "arm": arm, "compared": 0, "differ": 0, "sku_days_that_differ": 0, "of_sku_days": 0, "money_checked": 0}
        states = Counter()
        for pair, base in pairs.items():
            for k in training_seeds(arm):
                key, without = (arm, *pair, k), (arm, *base, k)
                if key not in c.records:
                    continue
                if without not in c.records:
                    f.put("play_without_a_counterpart", [{"variant": LABELS[param], "episode": R.show(key)}])
                    continue
                r, b = c.records[key], c.records[without]
                days = [R.trajectory(c.log.runs[x["run_id"]], at) for x, at in ((r, key), (b, without))]
                f.used.update((r["run_id"], b["run_id"]))
                state, moved = compared(*days)
                if state == "same":
                    row["money_checked"] += 1
                    state = "same" if abs(r["profit"] - b["profit"] + r[COST[param]] - b[COST[param]]) <= 0.01 else "money"
                row["compared"] += 1
                states[state] += 1
                if state != "same":
                    row["differ"] += 1
                    row["sku_days_that_differ"] += moved
                    row["of_sku_days"] += max((v.size for v in days[0].values()), default=0)
                    faulty[R.show(key)] = {"play": "" if arm == "ppo" else "naive reads no cost, so the world or the simulator is at fault (10.6)",
                                           "other": "on the first day on which anything of a SKU differs, the action does not, so the world or the simulator is at fault (10.6)",
                                           "money": "it played alike and its money differs, so the world or the simulator is at fault (10.6)",
                                           "lacks": "its trajectory file lacks an array"}[state]
        f.put("play", [row])
        told = f"of {row['compared']} episodes of {arm} compared"
        words += [f"{n} {told} did not play as without the change."] if (n := row["differ"] - states["lacks"]) else []
        words += [f"{n} {told} {'has' if n == 1 else 'have'} a trajectory file that lacks an array."] if (n := states["lacks"]) else []
        words += [WAITING["world"]] if arm == "naive" and row["differ"] > states["lacks"] else []
    return faulty, " ".join(words)


def ranks(values):
    """1 for the highest. Equal values share a rank (D7), and an arm without a value has none."""
    return ["" if v is None else 1 + sum(x is not None and x > v + A.TIE for x in values) for v in values]


def ranked(c, arms, pairs, used):
    """{arm: its rank by the interquartile mean and by the mean of NS}, among the arms that know no true parameter."""
    some, own = with_a_gap(c, pairs, used), [a for a in arms if a in ARMS]
    middle = [middles(over_seeds(v, np.ones((v.shape[1], 1)))) if not np.isnan(v := ns(c, a, some, used)).all() else None for a in own]
    of = {k: ranks([m and float(m[k][0]) for m in middle]) for k in ("iqm", "mean")}
    return {a: {f"rank_by_{k}": of[k][own.index(a)] if a in own else "" for k in of} for a in arms}


def costs(c, f):
    """S9: the ranking with one cost at the top of its range, beside the one on the same pairs without the change."""
    changes, arms = varied(c), on_list(c, 4, which=lambda e: e["variant"] is not None)
    if not changes:
        return
    if why := shut(c, 1, *([2] if any(a.startswith("pac-") for a in arms) else []), 4):
        return f.wait("S9", why)
    counts, plain, under = recounted(c, "S9"), [], {}
    for param, pairs in changes.items():
        what, there = LABELS[param], of_ppo(c, pairs)
        values = {e["variant"]["value"] for x in c.log.lines[4] for e in x["episodes"] if (e["variant"] or {}).get("param") == param}
        if values != {TOPS[param]}:
            raise R.Refused(f"block 4's list has {param} at {A.join(map(str, sorted(values)))}, and S9 has it at {TOPS[param]} (7.5)")
        A.as_designed(f"S9's {param}", pairs, A.TEST_WORLDS * S9_SEEDS)
        faulty, words = unmoved(c, param, pairs, f) if param in COST else ({}, "")
        held = {} if counts else {k: (c.records[k]["held_input_days"], c.records[k]["days_run"]) for k in there}  # read by nothing before the recount
        odd = [R.show(k) for k, (n, days) in held.items() if n != (days if param in COST else 0)]
        alone = [x for x in odd if x not in faulty]  # D38: the count is wrong, and nothing else
        entry, why = released(c, param, faulty | dict.fromkeys(alone, ""))
        if (faulty or alone) and not entry:
            told = f"{len(odd)} of ppo's {len(there)} episodes there {'has' if len(odd) == 1 else 'have'} another number of held-input days than the design gives (4.3)."
            f.wait(f"S9, {what}", " ".join(filter(None, (words, told if alone else "", why, "" if WAITING["world"] in words else WAITING["cause"]))))
            continue
        marks, instead = [], []
        if faulty:
            row, under[param] = next(r for r in f.tables["play"] if (r["variant"], r["arm"]) == (what, "ppo")), entry["decision"]
            marks.append(f"{row['differ']} of {row['compared']} episodes differ ({entry['decision']})")
            instead.append(BESIDE_HELD["fault"].format(
                n=row["differ"], of=row["compared"], k=row["sku_days_that_differ"], K=row["of_sku_days"], those="that episode" if row["differ"] == 1 else "those episodes",
                cause=entry["cause"], decision=entry["decision"]))
        elif param in COST:
            plain.append(param)
        if alone:
            marks.append(f"the count of held-input days is not the expected one in {len(odd)} of {len(there)} episodes ({entry['decision']})")
            instead.append(BESIDE_HELD["count"].format(n=len(odd), of=len(there), cause=entry["cause"], decision=entry["decision"]))
            instead += [BESIDE_HELD["alike"]] if param in COST and not faulty else []  # D39
        now, before = ranked(c, arms, [*pairs], f.used), ranked(c, arms, [*pairs.values()], f.used)
        counted = " of ".join(str(sum(x)) for x in zip(*held.values(), strict=True))
        rows = beside(c, per_arm(c, arms, [*pairs], f.used), [*pairs.values()], f.used, "without")
        f.put("costs", [r | now[r["arm"]] | {f"without_{k}": v for k, v in before[r["arm"]].items()} | ({} if "pairs" not in r else {
            "mark": "; ".join(marks), "input_counts": counts, "held_input_days": counted if r["arm"] == "ppo" else ""}) for r in rows], variant=what)
        both_lists_of_gaps(c, [*pairs], f, f"S9 {param}")
        if instead:
            f.say(f"S9 {param}", " ".join([BESIDE_HELD["under a decision"], *instead]))
        elif param in COST:
            f.say(f"S9 {param}", on_held_inputs(param))
    if plain:
        f.say("S9", " ".join([MEASURES["S9"], *(BESIDE_HELD["not said"].format(variant=VARIANT[p], decision=d) for p, d in under.items())]))


# -------------------------------------------------------------------- 4.3: the inputs that training never varied
def official(c, campaign):
    """The official episodes of a campaign on the development pairs (10.1), in the place of the checked records. A second look is never read (7.1). An arm in
    two versions is refused."""
    first, versions = {}, {}
    for run in c.log.runs.values():  # in the order of their starts
        if run.campaign != campaign or not run.ok or run.sealed or run.id in c.log.config["stale"]:
            continue
        if what := R.files_differ(run, []):
            raise R.Refused(f"{run.id} of {campaign}: {what}")
        if versions.setdefault(run.arm, R.version(run.start)) != R.version(run.start):
            raise R.Refused(f"{campaign} has two versions of {run.arm}, and the configuration does not tell them apart (7.1)")
        for k, r in run.records.items():
            first.setdefault(k, r)
    return replace(c, records=first, missing={})


PLACES = {"P_test": "the input counts on P_test, and 4.3's sentences beside C2.1", "dev-v1": "the input counts on the development worlds", "S8": "the input counts in S8",
          "S9": "the input counts in S9"}
INPUT_DAYS = {"held": "held_input_days", "untrained": "untrained_input_days", "at the clip": "clip_input_days"}
WHAT_A_SHARE_SAYS = ("The untrained-input share bounds how often an untrained input moved, not how much the action changed. It detects new values of single inputs, not new "
                     "combinations. It also misses inputs that varied rarely in training. For them the clip-input share gives an upper bound on how often such an input was "
                     "clipped, and it is silent on moves that stay inside the clip.")  # 4.3
RECORD_OF_T36 = "The frozen normaliser clips at {clip} and has an epsilon of {epsilon}; the structural scales are {scales} ({decision})."
BESIDE_C21 = {  # 4.3
    "held": "On {share} of their test observations, an input that the design fixes differed from its fixed value ({inputs}); the trained policies did not see the difference.",
    "untrained": "On {share} of their test observations, an input that never varied in a policy's own training took a new value ({inputs}); the policies' response to it was not "
                 "trained (on the dev worlds: {dev}).",
    "at the clip": "On {share} of their test observations, a normalised input sat at the normaliser's clip of {clip} ({inputs}); on the dev worlds the share was {dev}. This "
                   "counts clipping that training may also have seen, and is an upper bound on how often a rarely-varied input was clipped; moves inside the clip are not "
                   "counted."}


def counted_on(c, part):
    """Where a part's input counts were taken: ({name: ppo's planned pairs}, the checked records that hold them, the event that a recount has to follow and what
    that is)."""
    if part == "dev-v1":
        dev = official(c, "dev-v1")
        pairs = sorted({k[1:3] for k in dev.records if k[0] == "ppo" and k[3] in R.PPO_SEEDS})
        last = max((c.log.runs[dev.records[k]["run_id"]].end_seq for k in of_ppo(dev, pairs)), default=0)
        return {"development worlds": pairs}, dev, (last, "the end of the last of its runs")
    sets = {"P_test": {"P_test": A.base_pairs(c, 1, ("ppo",))}, "S8": {"S8": [*twins(c)]}, "S9": {f"S9, {LABELS[p]}": [*pairs] for p, pairs in varied(c).items()}}[part]
    b = 4 if part == "S9" else 1
    return sets, c, (R.closing_notes(c.log, (b,))[b][-1].event["seq"], "the closing note of its block")


def recounted(c, part):
    """D31: "" once the integrity-auditor has counted ppo's input counts of a part again, else that they wait. The configuration's `recount` has the number of
    the auditor's note, which names the runs, or a decision. An entry that does not hold is refused."""
    entry = c.log.config.get("recount", {}).get(part)
    if entry is None:
        return WAITING["counts"]
    sets, of, after = counted_on(c, part)
    if not (runs := {of.records[k]["run_id"] for pairs in sets.values() for k in of_ppo(of, pairs)}):
        raise R.Refused(f"the recount of {part}: ppo's final seeds have no episode there, and no share stands without them (4.3)")
    return "" if R.recount(c.log, part, entry, after, [{r} for r in sorted(runs)] if part == "S8" else [runs]) else WAITING["counts"]


def percent(x):
    """A share in percent, with more digits where it would else be printed as 0.0% or as 100.0% although it is not."""
    y, digits = 100 * x, 1
    while y < 100 and float(A.num(y, digits)) == 100:
        digits += 1
    return f"{A.num(y, digits)}%"


def pooled(top, under):
    """A share over all episodes, and for each training seed. Both are pairs by training seeds."""
    return np.nansum(top) / np.nansum(under), np.nansum(top, 0) / np.nansum(under, 0)


def share_row(top, under):
    whole, seeds = pooled(top, under)
    return {"share": percent(whole)} | {str(k): percent(v) for k, v in zip(R.PPO_SEEDS, seeds, strict=True)}


def missing(c, pairs):
    """How many of ppo's planned episodes on these pairs are missing, by cause."""
    gone = [k for pair in pairs for seed in R.PPO_SEEDS if (k := ("ppo", *pair, seed)) not in c.records]
    known = Counter(str(c.missing[k][0]) for k in gone if k in c.missing)
    return f"{len(gone)} missing" + (f" ({', '.join(f'{x} {n}' for x, n in sorted(known.items()))})" if known else "") if gone else ""


def input_shares(c, f):
    """4.3: on how many days an input of the held set differed from its fixed value, one that never varied in training took a new value, and one sat at the
    normaliser's clip, each beside the share on the development worlds. No share stands before its recount, nor without its dev share (sections 19 and 20)."""
    parts = [part for part in PLACES if part in ("P_test", "dev-v1") or part == "S8" and twins(c) or part == "S9" and varied(c) and not shut(c, 4)]
    if shut(c, 1) or not A.base_pairs(c, 1, ("ppo",)):
        return
    why = {part: recounted(c, part) for part in parts}
    for part in parts:
        if why[part] or why["dev-v1"]:
            f.wait(PLACES[part], why[part] or f"no share stands without its dev share (4.3), which is {why['dev-v1']}")
    if why["dev-v1"]:
        return
    record, never = c.log.config.get("normaliser"), c.log.config.get("c_run")
    if not record or not never:
        raise R.Refused(f"the configuration has no record of {'each checkpoint' if record else 'the normaliser'}{chr(39)}s {'C_run' if record else 'clip, epsilon and scales'}, "
                        "and no share of ppo's inputs stands without it (4.3, T3.6)")
    never, _ = never[0], c.log.decision(never[1])
    c.log.decision(record["decision"])
    found = {}
    for part in (p for p in parts if not why[p]):
        sets, of, _ = counted_on(c, part)
        for where, pairs in sets.items():
            days, n = read(of, "ppo", pairs, f.used, "days_run"), len(of_ppo(of, pairs))
            if none := [str(k) for k, gone in zip(R.PPO_SEEDS, np.isnan(days).all(0), strict=True) if gone]:
                raise R.Refused(f"training seed {A.join(none)} has no episode on {where}, and 4.3 asks for the shares of each")
            beside = {"episodes": n, "missing": missing(of, pairs)}
            for name, what in INPUT_DAYS.items():
                v = read(of, "ppo", pairs, f.used, what)
                if np.isnan(v).sum() != np.isnan(days).sum():
                    raise R.Refused(f"an episode of ppo on {where} has no {what} (5.1)")
                found[where, name] = v, days
                f.put("input_shares", [{"on": where, "input": name} | share_row(v, days) | beside])
            new = np.nansum(found[where, "untrained"][0], 0)
            if odd := [str(k) for k, x in zip(R.PPO_SEEDS, new, strict=True) if x and not never.get(str(k))]:
                raise R.Refused(f"training seed {A.join(odd)} has days with an untrained input on {where}, and T3.6's record gives it no C_run (4.3)")
            for name in dict.fromkeys(x for k in of_ppo(of, pairs) for x in of.records[k]["clip_input_days_by_field"]):
                top, under = (read(of, "ppo", pairs, f.used, lambda r, name=name, x=x: r["clip_input_days_by_field"].get(name, {}).get(x)) for x in ("clipped", "input_days"))
                found[where, "field", name] = top, under
                f.put("clip_by_field", [{"on": where, "field": name} | share_row(top, under) | {"clipped": int(np.nansum(top)), "input_days": int(np.nansum(under))}])
    scales = A.join(f"{s} for `{x}`" for x, s in record["scales"].items())
    f.say("table input_shares", f"{WHAT_A_SHARE_SAYS} {RECORD_OF_T36.format(clip=record['clip'], epsilon=record['epsilon'], scales=scales, decision=record['decision'])}", where="caption")
    if not why["P_test"]:
        beside_c21(c, f, found, record, never)


def beside_c21(c, f, found, record, never):
    """4.3's three sentences beside C2.1, each only if its count is above zero on P_test. found: {(where, count): (its days, all days)}."""
    dev = "development worlds"

    def over_ten(where, name):
        whole, seeds = pooled(*found[where, name])
        return percent(whole), f"{percent(min(seeds))} to {percent(max(seeds))} over the ten training seeds"
    held = found["P_test", "held"][0]
    if n := int((held > 0).sum()):
        if not (named := c.log.config.get("held_days")):
            raise R.Refused(f"an input that the design fixes differed from its fixed value in {A.episodes(n)} of ppo on P_test, and the configuration's `held_days` has no "
                            "decision on it (4.3)")
        c.log.decision(named[1])
        f.say("H2 C2.1", BESIDE_C21["held"].format(share=over_ten("P_test", "held")[0], inputs=A.join(f"`{x}`" for x in named[0])))
    if (found["P_test", "untrained"][0] > 0).any():
        all_of = [{*never.get(str(k), [])} for k in R.PPO_SEEDS]
        names = dict.fromkeys(x for k in R.PPO_SEEDS for x in never.get(str(k), []))
        always, some = ([x for x in names if all(x in own for own in all_of) == whole] for whole in (True, False))
        listed = "; ".join(f"{words}, {A.join(f'`{x}`' for x in of)}" for words, of in (("in every seed", always), ("in some seeds only", some)) if of)
        (share, seeds), there = over_ten("P_test", "untrained"), over_ten(dev, "untrained")
        f.say("H2 C2.1", BESIDE_C21["untrained"].format(share=f"{share} ({seeds})", inputs=f"one or more of those that never varied in training: {listed}", dev=", ".join(there)))
    if (found["P_test", "at the clip"][0] > 0).any():
        fields = {k[2]: pooled(*v)[0] for k, v in found.items() if k[:2] == ("P_test", "field")}
        if gone := [f"`{x}`" for x in fields if (dev, "field", x) not in found]:
            raise R.Refused(f"the field {A.join(gone)} of `clip_input_days_by_field` has a count on P_test and none on the development worlds (4.3, 5.1)")
        listed = "; ".join(f"`{x}` on {percent(s)} of its input-days, {percent(pooled(*found[dev, 'field', x])[0])} on the development worlds" for x, s in fields.items() if s)
        (share, seeds), there = over_ten("P_test", "at the clip"), over_ten(dev, "at the clip")
        f.say("H2 C2.1", BESIDE_C21["at the clip"].format(share=f"{share} ({seeds})", clip=record["clip"], inputs=listed, dev=f"{there[0]} ({there[1]})"))


# -------------------------------------------------------------------------------------------------- the one result
def add(res, c):
    """What this module puts into the result of confirm.py's run (section 16 of its page): tables, claims and sentences."""
    f = Found(res.used)
    if odd := c.log.config.get("held_fault", {}).keys() - {"S8", *LABELS}:
        raise R.Refused(f"`held_fault` names {A.join(sorted(odd))}, and it can have S8 and the parameters of S9 (D36)")
    for what, part in (("the second list", lambda c, own: seconds(res, c, own)), ("7.3 and S6", per_set), ("S8", regimes), ("S9", costs), ("the input counts", input_shares)):
        own = Found(res.used)
        try:
            part(c, own)
        except R.Refused as e:
            if not res.first:  # section 16: the configuration was written for the later state
                raise
            own = Found(res.used)
            own.wait(what, str(e))
        for name, rows in own.tables.items():
            f.put(name, rows)
        f.sentences += own.sentences
    f.tables["intervals"] = count(f.tables)
    for name, text in CAPTIONS.items():
        if name in f.tables:
            f.say(f"table {name}", text, where="caption")
    if both := f.tables.keys() & res.tables.keys():
        raise R.Refused(f"two modules make a table {min(both)}")
    res.tables |= f.tables
    last = max((i for i, x in enumerate(res.sentences) if (x["place"], x["where"]) == ("H2", "results")), default=None)
    if last is not None:  # D28: beside C2.1, directly after H2's sentences
        res.sentences[last + 1:last + 1] = [x for x in f.sentences if x["place"] == "H2 C2.1"]
    res.sentences += [x for x in f.sentences if x["place"] != "H2 C2.1"]
