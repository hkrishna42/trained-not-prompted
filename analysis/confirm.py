"""The confirmatory analysis: protocol 7.2 to 7.8 and 8.4 to 8.6, and the sentences of 13.2 and 13.4 that they decide.

"W n" is an item of docs/review_responses/T3.7b-words.md (D-0306) and "point n" one of events 2874 and 2876. Which
episodes count is analysis/records.py's. The expected answers of the tests are in docs/review_responses/T3.7b-expected.md.

Always under ./h run exec --kind analysis --inputs R-...,R-... --config <file>.json (records.py says what the file holds):
  python -m analysis.confirm checks      --ledger <events.jsonl> --runs <folder> --blocks 1,3
  python -m analysis.confirm tests       --ledger <events.jsonl> --runs <folder> --families H2,H1
  python -m analysis.confirm sensitivity --ledger <events.jsonl> --runs <folder> --families H2
checks prints no score. tests refuses while a stop is open or a block that it reads is not closed, and then writes nothing.

Not here: S1 to S3 and S6 to S14, 7.3's descriptive summaries, 7.4's second list, 13.5's pilot sentences, 8.6's sentences on
held inputs, on the books' elasticity and on labels, 8.4's other figures for each level (the hindsight bound's, the ceiling's),
5.4's fallback, its small-gap pairs and what D is made of, and figures.
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.stats import norm, trim_mean

from analysis import records as R

SEED, SECOND = 20261223, 20261224  # 7.2: the first decides, the second only flags
DRAWS, EXACT, TIE = 100_000, 16, 1e-12
DELTA = 0.05  # the smallest difference of interest, in NS
ALPHA = {"H2": 0.025 / 2, "H1": 0.025, "H4": 0.025 / 9, "H5": 0.025 / 2}  # 7.5, for each direction; H3: alpha_h3
READS = {"H2": (1,), "H1": (1, 3), "H3": (1, 2, 3), "H4": (1, 4), "H5": (1, 3, 6)}  # 10.3
H3 = {"C3.1": ("llm-A-practice", "llm-A"), "C3.2": ("pac-A", "llm-A"), "C3.3": ("pac-B", "llm-B")}
TITLE_NEEDS_H1 = True  # W23: Hari decides whether a title that names prompting needs H1
B, POINTS = 20_000, 0.025  # 7.3's bootstrap, and 8.4's unadjusted 95% intervals of a curve's points

FAMILIES = {"s_b": "elasticity", "s_D": "the demand level", "d_L": "the lead time", "f_S": "the shelf-life divisor",
            "s_c": "books that misstate the unit cost"}  # 8.1
DIRECTIONS = [(f, d) for f in FAMILIES for d in ("down", "up") if (f, d) != ("d_L", "down")]
GROUPS = {"visible at day 0": ("s_D down", "s_D up", "d_L up"), "visible during the episode": ("f_S down", "f_S up"),
          "visible only through price moves, or never": ("s_b down", "s_b up", "s_c down", "s_c up")}  # 8.3
NAMES = {"ppo": "these policies", "heuristic": "the tuned heuristic", "pto": "the planner"}


def alpha_h3(comparisons):
    return 0.025 / len(comparisons)


def blocks(families):
    return tuple(sorted({b for f in families for b in READS[f]}))


def planned(models, h3, stretch):
    """7.5's two counts (W18): the comparisons on the list, and the p-values that are set against an alpha."""
    first = 2 + models + h3 + (1 + models if stretch else 0)
    return {"comparisons": first + 9 + 9, "tests": 4 * first + 4 * 9 + 2 * 9 + 2 * 9}


# --------------------------------------------------------------------------------------------- 7.2, the test
@lru_cache(maxsize=4)
def vectors(n, seed):
    """The sign vectors, 1 where a vector flips a pair, and what is added to both counts of a p-value (W8)."""
    if n <= EXACT:
        return ((np.arange(2**n)[:, None] >> np.arange(n)) & 1).astype(float), 0
    return np.random.default_rng(seed).integers(0, 2, size=(DRAWS, n), dtype=np.int8).astype(float), 1


def p_values(d, null=0.0, seed=SEED, stat="mean"):
    """The one-sided p-values that the mean of d is above null, and that it is below. stat="iqm": the interquartile mean.
    Two values count as equal within 1e-12 of the mean size of what they are made from, null included."""
    d = np.asarray(d, float)
    flips, extra = vectors(len(d), seed)
    if stat == "mean":
        excess = -2 * (flips @ (d - null)) / len(d)  # a vector's mean minus the observed one
    else:
        parts = [trim_mean((1 - 2 * f) * (d - null), 0.25, axis=1) for f in np.array_split(flips, len(flips) // 10_000 + 1)]
        excess = np.concatenate(parts) - trim_mean(d - null, 0.25)
    tie = TIE * (np.abs(d).mean() + abs(null))
    return tuple((np.count_nonzero(x) + extra) / (len(flips) + extra) for x in (excess >= -tie, excess <= tie))


def ends(d, alpha, seed=SEED):
    """The shifts that neither one-sided test rejects at alpha (W7). Each end is exact: the mean of the differences that some
    vector flips, or None for «no bound»."""
    d = np.asarray(d, float)
    flips, extra = vectors(len(d), seed)
    count = flips.sum(1)
    means = np.sort((flips @ d)[count > 0] / count[count > 0])
    spare = math.floor(alpha * (len(flips) + extra)) - extra - np.count_nonzero(count == 0)
    if spare < 0:
        return None, None
    lo, hi = float(means[spare]), float(means[-1 - spare])
    for null in (0.0, DELTA, -DELTA):  # an end that passes one of these by rounding alone is that value: test and interval agree
        up, down = p_values(d, null, seed)
        lo = null if lo > null and up > alpha else lo
        hi = null if hi < null and down > alpha else hi
    return lo, hi


def could_reject(n, alpha, stat="mean"):
    """Whether the smallest p-value that n pairs can give is at or below alpha (7.2). The interquartile mean trims its n // 4
    smallest differences whatever their sign, so 2^(n // 4) vectors tie with the observed one (event 2917)."""
    return n > EXACT or 2.0 ** ((n // 4 if stat == "iqm" else 0) - n) <= alpha


# ------------------------------------------------------------------------------------------------- printing
def num(x, digits=3):
    """Rounded, with more digits if it would else be printed as 0 or as delta although it is not (W7)."""
    x = round(float(x), 12) + 0.0  # + 0.0: no «-0.000»
    while any(x != t and float(f"{x:.{digits}f}") == t for t in (0.0, DELTA, -DELTA)):
        digits += 1
    return f"{x:.{digits}f}"


def span(pair, digits=3):
    return " to ".join("no bound" if e is None else num(e, digits) for e in pair)


def level(alpha):
    return f"{100 * (1 - 2 * alpha):.1f}".removesuffix(".0") + "%"


def join(parts):
    parts = list(parts)
    return parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} and {parts[-1]}"


# --------------------------------------------------------------------------------- 5.4, S5 and W20: the scores
@dataclass
class Data:
    """Two arms on the same pairs, at one level or along a curve. A missing value is NaN."""
    a: str                  # the arm named first; a difference is a minus b
    b: str
    pairs: list             # (base world ID, evaluation seed), in that order (W8)
    profit: dict            # arm: (pairs, levels, training seeds)
    own: dict               # arm: the same shape, True where its own programming error lost the episode (W20)
    naive: np.ndarray       # (pairs, levels), as the next two
    oracle: np.ndarray
    hindsight: np.ndarray   # its bound
    x: np.ndarray           # the shift size of each level
    names: dict = field(default_factory=dict)  # arm: how a sentence names it


@dataclass(frozen=True)
class How:
    """One way of scoring: the main analysis, or a rerun of S5 with W9's words for it."""
    name: str
    group: str = ""
    words: str = ""
    scale: str = "NS"
    stat: str = "mean"
    fill: str | None = None
    ten: bool = False
    beside: bool = False  # printed beside the others and not compared

    profit = property(lambda s: s.scale in ("raw", "share"))  # delta has no meaning there
    alone = property(lambda s: s.group if s.ten else s.words)  # its name in a sentence that names no group


MAIN = How("main")
RERUNS = (How("NS_h", "the normaliser", "the hindsight bound in the normaliser", scale="NS_h"),
          How("raw", "the normaliser", "raw profit", scale="raw"),
          How("raw, all pairs", scale="raw", beside=True),  # W15 (i): with the pairs whose D is 0 or less or not known
          How("share", "the normaliser", "profit as a share of the reference planner's without shift", scale="share"),
          How("iqm", "the summary statistic", "the interquartile mean", stat="iqm"),
          How("world", "how the anchors are averaged", "anchors averaged over each world's pairs", scale="world"),
          How("zero", "how missing episodes are scored", "missing episodes scored 0", fill="zero"),
          How("lowest", "how missing episodes are scored", "missing episodes scored at the arm's lowest result", fill="lowest"),
          How("ten", "the pairs with all ten seeds", "only those pairs", ten=True))


def compared(reruns):
    """The reruns that are held against the main classification, in S5's order."""
    return [(h, reruns[h.name]) for h in RERUNS if h.name in reruns and not h.beside]


def defined(data, how=MAIN):
    """The pairs on which a score exists at every level: D above zero (5.4), and the rerun's own denominator too."""
    if how.beside:
        return np.ones(len(data.pairs), bool)
    with np.errstate(invalid="ignore"):
        ok = data.oracle - data.naive > 0
        if how.scale == "NS_h":
            ok &= data.hindsight - data.naive > 0
        if how.scale == "share":
            ok &= data.oracle[:, :1] > 0
    return ok.all(1)


def applies(how, data):
    """Whether a rerun can differ from the main analysis at all: is an episode missing on a pair with a defined D?"""
    if how.beside:
        return not defined(data).all()
    lacks = {arm: np.isnan(p[defined(data)]).any() for arm, p in data.profit.items()}
    if how.ten:
        return any(lacks[arm] for arm, p in data.profit.items() if p.shape[2] > 1)
    return any(lacks.values()) if how.fill else True


@dataclass
class Scored:
    own: np.ndarray            # the differences, pairs by levels, each level on its own scale
    nominal: np.ndarray | None  # the same on 8.4's second scale; None for a profit scale
    ok: np.ndarray             # which of the pairs they are


def scored(data, how=MAIN, own=()):
    """The paired differences of one way of scoring. own: the arms whose own errors are scored at their lowest result (W20)."""
    ok, exists, there = defined(data, how), {}, {}
    scale_pairs = ok
    for arm, profit in data.profit.items():
        exists[arm] = ~np.isnan(profit)
        there[arm] = exists[arm] | (True if how.fill else data.own[arm] if arm in own else False)
        if how.ten and profit.shape[2] > 1:
            there[arm] = exists[arm]
            ok = ok & exists[arm].all((1, 2))
        ok = ok & there[arm].any(2).all(1)
    naive, top = data.naive.copy(), (data.hindsight if how.scale == "NS_h" else data.oracle).copy()
    if how.scale == "world":  # W15: averaged over that world's pairs in the analysis
        worlds = np.array([w for w, _ in data.pairs])
        for w in {w for w, used in zip(worlds, ok, strict=True) if used}:
            naive[worlds == w], top[worlds == w] = naive[ok & (worlds == w)].mean(0), top[ok & (worlds == w)].mean(0)
    means = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = top - naive
        for arm, profit in data.profit.items():
            score = profit if how.scale == "raw" else profit / data.oracle[:, :1, None] if how.scale == "share" else (
                (profit - naive[..., None]) / gap[..., None])
            if (there[arm] & ~exists[arm]).any():
                known = np.where(exists[arm] & scale_pairs[:, None, None], score, np.inf)
                filling = np.zeros(profit.shape[1]) if how.fill == "zero" else known.min((0, 2))  # by level, over all its seeds
                score = np.where(exists[arm], score, filling[None, :, None])
            means[arm] = np.where(there[arm], score, 0).sum(2) / there[arm].sum(2)
        d = (means[data.a] - means[data.b])[ok]
        return Scored(d, None if how.profit else d * (gap / gap[:, :1])[ok], ok)


def lost_to_own(data, how=MAIN):
    """For each arm the episodes that its own errors lost on the pairs that W20's second test takes. None where a rerun fills
    every missing episode itself."""
    return {arm: 0 if how.fill else int(data.own[arm][scored(data, how, (arm,)).ok].sum()) for arm in data.profit}


@dataclass(frozen=True)
class Test:
    """One one-sided test of 7.2, under 7.1's condition for an arm's own errors (W20)."""
    p: float
    own: float | None  # the p-value with the favoured arm's own errors at its lowest result; None if it has none
    alpha: float
    favours: str
    lost: int

    first = property(lambda s: s.p <= s.alpha)
    rejects = property(lambda s: s.first and (s.own is None or s.own <= s.alpha))
    withdrawn = property(lambda s: s.first and not s.rejects)


def judge(values, side, null, favours, lost, alpha, seed, stat="mean"):
    """values: from the arms whose own errors are scored to the value of each pair. side: 0 above null, 1 below it."""
    own = p_values(values((favours,)), null, seed, stat)[side] if lost[favours] else None
    return Test(p_values(values(()), null, seed, stat)[side], own, alpha, favours, lost[favours])


# ----------------------------------------------------------------------------- 7.5 and 7.6: one comparison
@dataclass
class Outcome:
    n: int
    estimate: float | None = None
    size: tuple = ()              # the estimate as it is, and with the first arm's own errors scored (H4's condition 1)
    ends: tuple | None = None
    own_ends: dict = field(default_factory=dict)
    up: Test | None = None        # a is ahead
    down: Test | None = None      # b is ahead
    below: Test | None = None     # 7.6: the difference is below delta, which favours b
    above: Test | None = None     # and above minus delta, which favours a
    drawn: bool = False           # some test used drawn sign vectors, so there is a second seed
    able: bool = False            # its tests could have rejected with these pairs (event 2917)

    @property
    def lead(self):
        return "none" if not self.n else "ahead" if self.up.rejects else "behind" if self.down.rejects else "neither"

    @property
    def equivalent(self):
        return None if self.below is None else self.below.rejects and self.above.rejects


def outcome(data, alpha, how=MAIN, seed=SEED):
    lost = lost_to_own(data, how)
    by_own = {}

    def values(own):
        if own not in by_own:
            by_own[own] = scored(data, how, own).own[:, 0]
        return by_own[own]

    n = len(values(()))
    if not n:
        return Outcome(0)

    def test(side, null, favours):
        return judge(values, side, null, favours, lost, alpha, seed, how.stat)

    middle = np.mean if how.stat == "mean" else lambda d: trim_mean(d, 0.25)
    size = tuple(float(middle(values(own))) for own in ((), (data.a,) if lost[data.a] else ()))
    o = Outcome(n, size[0], size, up=test(0, 0.0, data.a), down=test(1, 0.0, data.b), able=could_reject(n, alpha, how.stat))
    if not how.profit:
        o.below, o.above = test(1, DELTA, data.b), test(0, -DELTA, data.a)
    if how.stat == "mean":  # W7: with the interquartile mean there are p-values and no interval
        o.ends = ends(values(()), alpha, seed)
        o.own_ends = {arm: ends(values((arm,)), alpha, seed) for arm in lost if lost[arm]}
    o.drawn = max(map(len, by_own.values())) > EXACT
    return o


def mark(o):
    """What the results table says of tests that say nothing: 7.6 for a rerun (event 2917), W11 for the main analysis."""
    return "no pair left" if not o.n else "" if o.able else "could not have rejected"


@dataclass(frozen=True)
class Unchecked:
    """What stands for a yes of the main analysis that a rerun could not have given with its pairs (event 2917)."""
    how: How
    n: int
    against: str = ""  # the comparison
    value: str = ""    # the rerun's estimate, printed
    of: str = ""       # which estimate of a curve
    beyond: str = ""   # the value tested, if the estimate lies on its other side


def other_side(estimate, claims):
    """The values that the estimate lies on the wrong side of. claims: (value tested, 1 if the claim is above it, else -1)."""
    return " and ".join("zero" if null == 0 else f"{null}" for null, side in claims if side * (estimate - null) < -TIE)


def could_not_check(items, among=1):
    """7.6's sentences for reruns that could not have given a yes, one for each number of pairs, and one for each rerun without a
    pair (event 2917). among: how many comparisons the text before them is about; from two on, an estimate says whose it is."""
    items, out = list(dict.fromkeys(items)), []
    for n in dict.fromkeys(i.n for i in items if i.n):
        found = [i for i in items if i.n == n]
        reruns = dict.fromkeys(i.how.alone for i in found)
        parts = [" ".join(filter(None, (i.value, i.of, among > 1 and i.against, len(reruns) > 1 and f"with {i.how.alone}"))) for i in found]
        if len(found) == 1:
            said = f"estimate was {parts[0]}" + (f", on the other side of {found[0].beyond}" if found[0].beyond else "")
        else:
            said = "estimates were " + join(p + (f" (on the other side of {i.beyond})" if i.beyond else "") for p, i in zip(parts, found, strict=True))
        out.append(WORDS["unable"].format(reruns=join(reruns), n=n, estimates=said))
    for how in dict.fromkeys(i.how for i in items if not i.n):
        found = [i for i in items if i.how == how and not i.n]
        whose = [i.of for i in found] if all(i.of for i in found) else [i.against for i in found] if len(found) < among else []
        out.append(WORDS["no pair for it"].format(rerun=" ".join([how.alone, *([join(whose)] if whose else [])])))
    return out


@dataclass
class Study:
    """A comparison of 7.5 with its second seed and its reruns."""
    data: Data
    alpha: float
    main: Outcome
    second: Outcome | None
    reruns: dict

    def name(self, arm):
        return self.data.names.get(arm) or NAMES.get(arm, arm)

    def changes(self):
        """The reruns that give another classification (W9), on a profit scale by who is ahead alone. A rerun that could not have
        rejected shows no dependence, and is left to unchecked()."""
        return [(h, o) for h, o in compared(self.reruns) if o.able and self.differs(o, h.profit)]

    def unchecked(self):
        """The yeses of the main analysis that a rerun could not have given (event 2917). The estimate is turned as in the
        sentence before it, so that it favours the arm that is ahead (W10)."""
        m, sign, out = self.main, -1 if self.main.lead == "behind" else 1, []
        a, b = self.name(self.data.a), self.name(self.data.b)
        for h, o in compared(self.reruns):
            claims = [(0, 1)] if m.lead in ("ahead", "behind") else []
            claims += [(DELTA, -1), (-DELTA, 1)] if m.equivalent and not h.profit else []
            if claims and not o.able:
                x = sign * o.estimate if o.n else 0.0
                out.append(Unchecked(h, o.n, f"for {b} against {a}" if sign < 0 else f"against {b}", num(x) if o.n else "",
                                     beyond=other_side(x, claims) if o.n else ""))
        return out

    def differs(self, o, by_lead=False):
        return o.lead != self.main.lead or not by_lead and o.equivalent != self.main.equivalent

    def says(self, how, o):
        a, b = self.name(self.data.a), self.name(self.data.b)
        lead = {"ahead": f"{a} ahead of {b}", "behind": f"{b} ahead of {a}", "neither": f"{a} not distinguished from {b}"}[o.lead]
        same = how.profit or o.equivalent == self.main.equivalent
        return lead + ("" if same else ", and practically equivalent" if o.equivalent else ", and not practically equivalent")

    def flags(self):
        """W9's sentences: the second seed, then one for all reruns."""
        unstable = self.second is not None and self.differs(self.second)
        return ([WORDS["unstable"].format(other=self.says(MAIN, self.second))] if unstable else []) + depends(self.changes(), self.says)

    def withdrawn(self):
        """W20's sentences: for a lead, then for practical equivalence (point 8)."""
        m = self.main
        out = [taken_back(t, self.name) for t in (m.up, m.down) if t and t.withdrawn]
        if m.below and m.below.first and m.above.first and not m.equivalent:
            tests = [t for t in (m.above, m.below) if t.withdrawn]
            n, arms = sum(t.lost for t in tests), join(whose(t.favours, self.name) for t in tests)
            out.append(WORDS["not equivalent"].format(other=self.name(self.data.b), delta=DELTA, episodes=episodes(n), arms=arms,
                                                      their="its" if len(tests) == 1 else "their", were="was" if n == 1 else "were"))
        return out

    def figures(self, turned=False):
        """The difference and its interval. turned: the arm named second first, so the signs and the ends change places (W10)."""
        o, (lo, hi) = self.main, self.main.ends
        if turned:
            lo, hi = (None if e is None else -e for e in (hi, lo))
        return f"{num(-o.estimate if turned else o.estimate)}, {level(self.alpha)} interval {span((lo, hi))}"

    left_out = property(lambda s: left_out(s.data))
    fewer_seeds = property(lambda s: fewer_seeds(s.data))

    def seed_values(self):
        """7.2: for each training seed the mean over pairs of its NS minus the other arm's, and its own interquartile mean."""
        ns, other, _ = per_seed(self.data)
        return {"T_k": np.nanmean(ns[:, 0] - np.nanmean(other[:, 0], 1, keepdims=True), 0), "IQM of NS": seeds_iqm(ns[:, 0])}


def per_seed(data):
    """The NS of the two arms on the pairs of the main analysis (pairs, levels, training seeds), and the pairs' gaps."""
    ok = scored(data).ok
    low, gap = data.naive[ok][..., None], (data.oracle - data.naive)[ok][..., None]
    return (data.profit[data.a][ok] - low) / gap, (data.profit[data.b][ok] - low) / gap, gap[..., 0]


def seeds_iqm(ns):
    return np.array([trim_mean(v[~np.isnan(v)], 0.25) for v in ns.T])


def compare(data, alpha):
    main = outcome(data, alpha)
    second = outcome(data, alpha, seed=SECOND) if main.drawn else None
    return Study(data, alpha, main, second, {h.name: outcome(data, alpha, h) for h in RERUNS if (main.n or h.beside) and applies(h, data)})


def left_out(data, how=MAIN):
    """The pairs that are out, each level and reason (5.4, 7.1, 8.4). For a rerun, those that its own denominator takes out of the
    main analysis (S5)."""
    if how is not MAIN:
        gone = defined(data) & ~defined(data, how)
        bad = {"J_oracle is 0 or less": data.oracle[:, :1] <= 0} if how.scale == "share" else {
            "no episode of hindsight": np.isnan(data.hindsight), "D_h is 0 or less": data.hindsight - data.naive <= 0}
        return [{"pair": data.pairs[i], "level": int(j), "reason": reason} for reason, at in bad.items() for i, j in np.argwhere(at) if gone[i]]
    out, ok = [], scored(data).ok
    for i, j in np.argwhere(~ok[:, None] & np.ones_like(data.naive, bool)):
        lacks = [name for name, v in (("naive", data.naive), ("oracle", data.oracle)) if np.isnan(v[i, j])]
        lacks += [arm for arm, p in data.profit.items() if np.isnan(p[i, j]).all()]
        reasons = [f"no episode of {name}" for name in lacks]
        reasons += ["D is 0 or less"] if data.oracle[i, j] - data.naive[i, j] <= 0 else []
        out += [{"pair": data.pairs[i], "level": int(j), "reason": reason} for reason in reasons]
    return out


def fewer_seeds(data):
    """The pairs that stay in with fewer training seeds than the arm has, and at which level (7.1)."""
    return [{"pair": data.pairs[i], "level": int(j), "seeds": int((~np.isnan(p[i, j])).sum())} for p in data.profit.values()
            for i, j in np.argwhere(np.isnan(p).any(2)) if scored(data).ok[i]]


def episodes(n):
    return "one episode" if n == 1 else f"{n} episodes"


def whose(arm, name):
    return "the trained policy" if arm == "ppo" else name(arm)


def taken_back(t, name):
    return WORDS["taken back"].format(arm=whose(t.favours, name), episodes=episodes(t.lost), were="was" if t.lost == 1 else "were")


def depends(changes, says):
    """W9's one sentence on every rerun that changes a classification."""
    if not changes:
        return []
    results = {}
    for how, o in changes:
        results.setdefault(says(how, o), []).append(how.words)
    return [WORDS["depends"].format(what=join(dict.fromkeys(how.group for how, _ in changes)), results="; ".join(
        f"with {join(words)}, the result is {result}" for result, words in results.items()))]


# ----------------------------------------------------------------------------------- 8.4 and 8.5: a curve
def categorise(points, x, ahead, last_above):
    """8.5's category of a point-estimate curve and where it crosses zero (W13). A point is above zero, or at or below it."""
    points, above = np.asarray(points, float), np.asarray(points) > 0
    at = np.flatnonzero(above[1:] != above[:-1])
    crossings = [float(x[i] + (x[i + 1] - x[i]) * points[i] / (points[i] - points[i + 1])) for i in at]
    if len(crossings) > 1:
        return "M", crossings
    if not ahead:
        return "R" if last_above else "U", crossings
    return "Z" if not above[0] else "N" if above.all() else "B", crossings


@dataclass
class CurveOutcome:
    n: int
    x: np.ndarray = None
    level: np.ndarray = None      # the difference at each level (its mean, or the rerun's interquartile mean), on the level's own scale
    level0: np.ndarray = None     # and on the nominal one
    slope: tuple = ()             # on the two scales, or on the one profit scale
    ends: tuple = ()              # its intervals
    outer: tuple = ()             # the difference at the outermost level, on the two scales
    outer_ends: tuple = ()
    own_ends: dict = field(default_factory=dict)  # arm: the four intervals with its own errors scored (W20)
    falls: tuple = ()             # a test for each scale
    rises: tuple = ()
    under: tuple = ()             # condition 3: below delta at the outermost level
    above: Test | None = None     # 8.5's two tests at the outermost level, on the level's own scale
    below: Test | None = None
    nominal: Outcome | None = None  # C2.1 (or C2.2), scored in the same way
    drawn: bool = False
    able: bool = False            # the curve's own tests could have rejected with these pairs (event 2917)

    @property
    def changes(self):
        return tuple("declined" if f.rejects else "rose" if r.rejects else "none" for f, r in zip(self.falls, self.rises, strict=True))

    @property
    def joint(self):
        """H4a's classification: declined, rose, none, one (scale only) or opposite."""
        found = set(self.changes)
        return found.pop() if len(found) == 1 else "one" if "none" in found else "opposite"

    @property
    def conditions(self):
        """H4b's three (section 1). The size has to hold for both estimates (point 7)."""
        return self.nominal.lead == "ahead" and self.big, *(bool(tests) and all(t.rejects for t in tests) for tests in (self.falls, self.under))

    @property
    def out_of_reach(self):
        """For each of the three, whether too few pairs are the only reason that it can have to fail (event 2917)."""
        return not self.nominal.able and self.big, not self.able, not self.able

    big = property(lambda s: min(s.nominal.size, default=DELTA) >= DELTA - TIE)
    supported = property(lambda s: all(s.conditions))
    last = property(lambda s: "above" if s.above.rejects else "below" if s.below.rejects else None)
    kind = property(lambda s: categorise(s.level, s.x, s.nominal.lead == "ahead", s.last == "above") if s.n else (None, []))
    category = property(lambda s: s.kind[0])
    crossings = property(lambda s: s.kind[1])
    withdrawn = property(lambda s: [t for t in (*s.falls, *s.rises, *s.under, s.above, s.below) if t and t.withdrawn])


def slopes(d, x):
    """Each pair's least-squares slope on the shift size (8.4). What rounding leaves of a slope of zero is zero: its sign is the same
    on many pairs, and 7.2's test would take it for a change."""
    w = x - x.mean()
    w /= w @ w
    slope = d @ w
    return np.where(np.abs(slope) <= TIE * (np.abs(d) @ np.abs(w)), 0.0, slope)


def curve_outcome(data, nominal, how=MAIN, seed=SEED):
    alpha, lost, by_own = ALPHA["H4"], lost_to_own(data, how), {}

    def of(own):
        if own not in by_own:
            by_own[own] = scored(data, how, own)
        return by_own[own]

    main = of(())
    if not len(main.own):
        return CurveOutcome(0, nominal=nominal)
    scales = ("own",) if how.profit else ("own", "nominal")

    def test(value, side, null, favours):
        return judge(lambda own: value(of(own)), side, null, favours, lost, alpha, seed, how.stat)

    def slope(scale):
        return lambda s: slopes(getattr(s, scale), data.x)

    def last(scale):
        return lambda s: getattr(s, scale)[:, -1]

    def middle(d):  # over the pairs
        return d.mean(0) if how.stat == "mean" else trim_mean(d, 0.25)

    k = len(scales)
    of_scales = [slope(s) for s in scales] + ([] if how.profit else [last(s) for s in scales])  # delta and zero at the outermost level
    values = tuple(float(middle(v(main))) for v in of_scales)
    o = CurveOutcome(len(main.own), data.x, middle(main.own), None if how.profit else middle(main.nominal), nominal=nominal,
                     slope=values[:k], outer=values[k:], able=could_reject(len(main.own), alpha, how.stat),
                     falls=tuple(test(slope(s), 1, 0.0, data.b) for s in scales),
                     rises=tuple(test(slope(s), 0, 0.0, data.a) for s in scales))
    if how.stat == "mean":
        found = tuple(ends(v(main), alpha, seed) for v in of_scales)
        o.ends, o.outer_ends = found[:k], found[k:]
        o.own_ends = {arm: tuple(ends(v(of((arm,))), alpha, seed) for v in of_scales) for arm in lost if lost[arm]}
    if not how.profit:
        o.under = tuple(test(last(s), 1, DELTA, data.b) for s in scales)
        o.above, o.below = test(last("own"), 0, 0.0, data.a), test(last("own"), 1, 0.0, data.b)
    o.drawn = max(len(s.own) for s in by_own.values()) > EXACT
    return o


JOINT = {"declined": "a decline", "rose": "a rise", "none": "no change", "one": "a change on one scale only",
         "opposite": "opposite changes on the two scales", "neither": "neither a decline nor a rise"}
VERBS = {"declined": "declined", "rose": "rose", "none": "did not change by an amount the design could establish"}
SLOPES = ("for the slope against each level's own reference gap", "for the slope against the gap without shift")
OUTER = ("at the outermost level against its own reference gap", "at the outermost level against the gap without shift")


@dataclass
class Curve:
    """A family-direction: H4a, H4b and 8.5's category, with the second seed and the reruns."""
    data: Data
    family: str
    direction: str
    main: CurveOutcome
    second: CurveOutcome | None
    reruns: dict
    c21: str                      # the figures of the nominal comparison

    key = property(lambda s: f"{s.family} {s.direction}")
    left_out = property(lambda s: left_out(s.data))
    fewer_seeds = property(lambda s: fewer_seeds(s.data))

    def changed(self, o):
        """The conditions of H4b that a rerun turns round, those left out that fail for want of pairs alone (event 2917)."""
        lost = self.main.supported
        return [i + 1 for i, (x, y) in enumerate(zip(o.conditions, self.main.conditions, strict=True)) if x != y and not (lost and o.out_of_reach[i])]

    def parts(self, how, o):
        """What of a rerun's classification differs, in words (W9), and not for want of pairs alone (event 2917). On a profit
        scale only the slope is compared (S5)."""
        m, out = self.main, []
        joint = [j if not how.profit or j in ("declined", "rose") else "neither" for j in (o.joint, m.joint)]
        if o.able and joint[0] != joint[1]:
            out.append(JOINT[joint[0]])
        if how.profit:
            return out
        if o.supported != m.supported and self.changed(o):
            out.append(f"H4b {'' if o.supported else 'not '}supported (section 1, condition {join(map(str, self.changed(o)))})")
        if o.able and o.last != m.last:
            who = {"above": "the trained policy ahead", "below": "the tuned heuristic ahead", None: "neither arm ahead"}[o.last]
            out.append(f"{who} at the outermost level")
        return out

    def changes(self):
        return [(h, o) for h, o in compared(self.reruns) if self.parts(h, o)]

    def unchecked(self):
        """The yeses of the main analysis that a rerun could not have given with its pairs (event 2917)."""
        m, out = self.main, []
        for h, o in compared(self.reruns):
            moved = m.changes if not h.profit else m.changes[:1] if m.joint in ("declined", "rose") else ()
            h4b = not h.profit and m.supported and not o.supported and not self.changed(o)
            claims = [(0, {"above": 1, "below": -1}[m.last])] if m.last and not h.profit else []
            if not o.n and (h4b or claims or set(moved) - {"none"}):
                out.append(Unchecked(h, 0))
            elif not o.able:
                out += [Unchecked(h, o.n, value=num(x, 4), of="for the slope" if h.profit else where, beyond=other_side(x, [(0, 1 if way == "rose" else -1)]))
                        for x, way, where in zip(o.slope, moved, SLOPES, strict=False) if way != "none"]
                for i, x in enumerate(o.outer):
                    if tested := (claims if i == 0 else []) + ([(DELTA, -1)] if h4b else []):
                        out.append(Unchecked(h, o.n, value=num(x), of=OUTER[i], beyond=other_side(x, tested)))
            if h4b and not o.conditions[0]:
                out.append(Unchecked(h, o.nominal.n, value=num(o.nominal.estimate) if o.nominal.n else "", of="without shift"))
        return out

    def flags(self):
        unstable = self.parts(MAIN, self.second) if self.second else []
        return ([WORDS["unstable"].format(other=join(unstable))] if unstable else []) + depends(
            self.changes(), lambda how, o: join(self.parts(how, o)))

    def seed_values(self):
        """7.2's ten values for H4's comparisons: each training seed's slope and difference at the outermost level, on the two scales,
        and its interquartile mean of NS there. A pair counts for the seeds whose episodes the value needs."""
        ns, other, gap = per_seed(self.data)
        own = np.moveaxis(ns - np.nanmean(other, 2, keepdims=True), 1, 2)  # pairs, training seeds, levels
        scales = {"own": own, "nominal": own * (gap / gap[:, :1])[:, None]}
        return {**{f"T_k slope_{k}": np.nanmean(slopes(v, self.data.x), 0) for k, v in scales.items()},
                **{f"T_k outermost_{k}": np.nanmean(v[..., -1], 0) for k, v in scales.items()}, "IQM of NS outermost": seeds_iqm(ns[:, -1])}

    def ratio(self):
        """The mean over the pairs of D at the outermost level over D without shift."""
        gap = (self.data.oracle - self.data.naive)[scored(self.data).ok]
        return float((gap[:, -1] / gap[:, 0]).mean())

    def change_sentence(self):
        """H4a's sentence of 8.6, with both slopes and both intervals."""
        m, words = self.main, {"family": FAMILIES[self.family], "direction": self.direction}
        own, nominal = (f"{num(s, 4)}|{level(ALPHA['H4'])} interval {span(e, 4)}" for s, e in zip(m.slope, m.ends, strict=True))
        if m.joint in VERBS:
            (g, i), (g0, i0) = own.split("|"), nominal.split("|")
            return WORDS["change"].format(**words, verb=VERBS[m.joint], slope=g, interval=i, slope0=g0, interval0=i0)
        return WORDS["changes"].format(**words, verb=VERBS[m.changes[0]], own="slope " + own.replace("|", ", "), verb0=VERBS[m.changes[1]],
                                       nominal="slope " + nominal.replace("|", ", "), verdict=WORDS[m.joint], ratio=num(self.ratio()))

    def sentences(self):
        """8.6's sentences for this family-direction, in order. Against pto they are S4's (W16)."""
        m, other = self.main, self.data.b
        words = {"family": FAMILIES[self.family], "direction": self.direction}
        if not m.n:
            return [secondary(WORDS["no pair"].format(**words), other)]
        out = []
        if m.nominal.lead == "ahead" and min(m.nominal.size) < DELTA - TIE:
            as_is, scored_too = m.nominal.size
            n = m.nominal.up.lost
            out.append(WORDS["small"].format(delta=DELTA) if as_is < DELTA - TIE else WORDS["small with own errors"].format(
                estimate=num(as_is), delta=DELTA, episodes=episodes(n), second=num(scored_too)))
        boot = bootstrap(self.data) if m.category == "B" else None
        out += category_sentences(m.level, m.x, self.family, self.direction, m.nominal.lead == "ahead", m.last, m.supported,
                                  c21=self.c21, boot=boot, voice=None)
        out.append(self.change_sentence())
        if not m.able:
            out.append(WORDS["too few"].format(n=m.n))
        if m.under[0].rejects != m.under[1].rejects:
            scale = "each level's own reference gap" if m.under[0].rejects else "the gap without shift"
            out.append(WORDS["one scale under"].format(delta=DELTA, scale=scale))
        name = {**NAMES, **self.data.names}
        out += dict.fromkeys(taken_back(t, lambda arm: name.get(arm, arm)) for t in m.withdrawn)
        return [secondary(s, other) for s in out + self.flags() + could_not_check(self.unchecked())]


def curve(data, nominal, family, direction):
    """nominal: the comparison of the same two arms without shift, C2.1 or C2.2."""
    def of(how, seed=SEED):
        return curve_outcome(data, nominal.second or nominal.main if seed == SECOND else nominal.reruns.get(how.name, nominal.main), how, seed)
    main = of(MAIN)
    return Curve(data, family, direction, main, of(MAIN, SECOND) if main.n and (main.drawn or nominal.second) else None,
                 {h.name: of(h) for h in RERUNS if main.n and (applies(h, data) or h.name in nominal.reruns and not h.beside)},
                 nominal.figures() if nominal.main.n else "no pair left")


def location(family, direction, x):
    """A shift size in the family's own factor (8.1)."""
    if family == "d_L":
        return x
    factor = math.exp(x if direction == "up" else -x)
    return factor if family in ("s_b", "f_S") else factor - 1


def shift_size(family, value):
    """(direction, shift size) of a level given in the family's factor."""
    if family == "d_L":
        return "up", float(value)
    size = math.log(value if family in ("s_b", "f_S") else 1 + value)
    return "up" if size > 0 else "down", abs(size)


def quantiles(values):
    """The ends of a 95% percentile interval, None if beyond the range. A quantile next to «beyond the range» is beyond (W18)."""
    v, out = np.sort(values), []
    for q in (0.025, 0.975):
        at = q * (len(v) - 1)
        lo, hi = v[math.floor(at)], v[math.ceil(at)]
        out.append(None if np.isinf(hi) else float(lo + (hi - lo) * (at - math.floor(at))))
    return tuple(out)


def bootstrap(data):
    """7.3's and 8.5's bootstrap of the break-even: seeds within each world, then the training seeds, the same at every level."""
    s, rng = scored(data), np.random.default_rng(SEED)
    worlds = np.array([w for w, _ in data.pairs])[s.ok]
    drawn = [np.flatnonzero(worlds == w)[rng.integers(0, (worlds == w).sum(), size=(B, (worlds == w).sum()))] for w in sorted(set(worlds))]
    counts = np.stack([(np.concatenate(drawn, 1) == i).sum(1) for i in range(len(worlds))], 1).astype(float)
    d = [0.0] * len(data.x)  # for each level, pairs by resamples; NaN where no drawn training seed has an episode
    for ns, sign in zip(per_seed(data), (1, -1), strict=False):
        k = ns.shape[2]
        picks = rng.integers(0, k, size=(B, k)) if k > 1 else np.zeros((B, 1), int)
        seeds = np.stack([(picks == i).sum(1) for i in range(k)]).astype(float)
        there = ~np.isnan(ns)
        with np.errstate(invalid="ignore", divide="ignore"):
            d = [x + sign * (np.where(there[:, j], ns[:, j], 0) @ seeds) / (there[:, j] @ seeds) for j, x in enumerate(d)]
    weight = counts.T * ~np.any([np.isnan(x) for x in d], 0)  # 8.4's pair rule, in each resample
    kept = weight.sum(0)
    total = np.stack([(np.nan_to_num(x) * weight).sum(0) for x in d], 1)[kept > 0] / kept[kept > 0][:, None]
    where = np.array([first_zero(points, data.x) for points in total])
    lo, hi = quantiles(where)
    return {"lo": lo, "hi": hi, "beyond": float(np.isinf(where).mean())}


def first_zero(points, x):
    """8.5's location in one resample: 0 if the advantage is not above zero without shift, inf if it never gets to zero."""
    at = np.flatnonzero(points <= 0)
    if not len(at):
        return np.inf
    j = at[0]
    return 0.0 if j == 0 else x[j - 1] + (x[j] - x[j - 1]) * points[j - 1] / (points[j - 1] - points[j])


# ------------------------------------------------------------------------------ 8.6, 13.2 and 13.4: the words
GAP = "the gap between a naive rule and a reference planner that knows the true demand and cost parameters"
STORE = "on held-out store-windows of a simulated grocery store"
BOTH_GAPS = "against each level's own reference gap and against the gap without shift"
WORDS = {
    # 13.2, H2
    "H2 holds": "Under equal, logged tuning budgets, these trained policies closed more of " + GAP + " than both a tuned base-stock "
                "heuristic with expiry-triggered markdowns and a stochastic predict-then-optimise planner, " + STORE + " ({heuristic}; {pto}).",
    "H2 behind": "Under equal, logged tuning budgets, {arms} closed more of " + GAP + " than these trained policies, " + STORE + " ({figures})",
    "H2 split": ", while these policies closed more of the gap than {arm} ({figures})",
    "H2 behind one": " and these policies were not distinguished from {arm} ({figures})",
    "H2 unclear": "Under equal, logged tuning budgets, these trained policies were not distinguished from {arm}, " + STORE + " ({figures})",
    "H2 ahead of one": " and were ahead of {arm} ({figures})",
    "sensitivity": "Against {arm}, the design could not establish whether the difference lies within {delta}; it could detect differences "
                   "of about {mde}, and its equivalence test at {delta} had power of about {power}.",
    "no sensitivity": "Against {arm}, the design could not establish whether the difference lies within {delta}.",
    "too few": "With {n} pairs left, this test could not have rejected, whatever the differences were.",
    "equivalent": "The difference from {arm} was established to be smaller than {delta}, the smallest difference of interest, in either "
                  "direction.",
    # 13.2, H1
    "H1 holds": "These policies also closed more of the gap than each prompted language model tested ({models}).",
    "H1 behind": "{model} ({date}) closed more of the gap than these policies ({figures}).",
    "H1 unclear": "Against {model}, the difference was not distinguished{clause}.",
    "detect": "the design could detect differences of about {mde} (7.8)",
    "six": "with six pairs, the test could establish a lead only if all six differences went the same way (7.8)",
    "H1 none": "There is no result against {model}, because {reasons}.",
    # 7.6 (W9 and event 2917) and 7.1 (W20)
    "unstable": "This result is Monte Carlo-unstable: a second set of sign vectors gives {other}.",
    "depends": "This depends on {what}: {results}.",
    "unable": "This could not be checked with {reruns}: with {n} pairs, that test could not have rejected, whatever the differences were. "
              "Its {estimates}.",
    "no pair for it": "This could not be checked with {rerun}: no pair was left for it.",
    "taken back": "On the episodes it completed, the test favoured {arm}. It no longer did once the {episodes} that {arm} lost to its own "
                  "errors {were} scored at its lowest result, so we do not make the claim.",
    "not equivalent": "On the episodes completed, the difference from {other} was smaller than {delta}. This was no longer established "
                      "once the {episodes} that {arms} lost to {their} own errors {were} scored at the lowest result, so we do not claim it.",
    # 8.3 (D-0271) and 8.6
    "d_L up": "visible at day 0 to the heuristic and to the trained arm's order formula, which both count the stock on order; to the "
              "trained policies' network only through its consequences",
    "small": "The nominal advantage was itself below {delta}, the smallest difference of interest, so H4's question of when it "
             "disappears does not arise. The curves below are descriptive.",
    "small with own errors": "On the episodes it completed, the trained policy's nominal advantage was {estimate}, at least {delta}. With "
                             "the {episodes} that it lost to its own errors scored at its lowest result, it was {second}, below {delta}. We "
                             "therefore do not count the advantage as one of practical size, and H4's question of when it disappears does "
                             "not arise. The curves below are descriptive.",
    "B": "Under {family} moved {direction}, the trained policy's advantage over the tuned heuristic reached zero at an estimated {s} (95% "
         "interval {ends}; in {beyond} of bootstrap resamples it did not reach zero within the range).",
    "N": "Within the pre-registered range of {family} ({nominal} to {extreme}), the trained policy's advantage over the tuned heuristic did "
         "not disappear. This bounds the simulator error the finding tolerates only within that range. It says nothing about larger "
         "errors or about real stores.",
    "N, H4b": "Under {family} moved {direction}, the trained policy's advantage over the tuned heuristic declined and fell below {delta} by "
              "the outermost level ({extreme}), " + BOTH_GAPS + ", but stayed positive throughout the pre-registered range. We do not "
              "claim that it reached zero.",
    "R": "Without shift, the trained policy was not established ahead of the tuned heuristic ({c21}). Under {family} moved {direction} it "
         "moved ahead from an estimated {s}, and was established ahead at the outermost level.",
    "R, no crossing": "Without shift, the trained policy was not established ahead of the tuned heuristic ({c21}). Under {family} moved "
                      "{direction} its estimated advantage was above zero at every level, so there is no crossing, and it was "
                      "established ahead at the outermost level.",
    "U": "Without shift, the trained policy was not established ahead of the tuned heuristic, and it was not established ahead at the "
         "outermost level of {family} moved {direction}. No break-even is defined.",
    "M": "The advantage changed sign more than once across {family} moved {direction} (at {s}). We report the curve and give no single "
         "break-even.",
    "Z": "On all test pairs the trained policy was established ahead of the tuned heuristic without shift ({c21}), but on the pairs of this "
         "curve its advantage without shift was not above zero ({first}). No break-even is defined for {family} moved {direction}.",
    "H4b too": "The decline, and the advantage at the outermost level falling below {delta}, were both established, " + BOTH_GAPS + ".",
    "last below": "At the outermost level the tuned heuristic was established ahead.",
    "last above": "At the outermost level the trained policy was established ahead.",
    "no pair": "No pair of {family} moved {direction} was left, so there is no result and no category.",
    "change": "As {family} moved {direction}, the trained policies' advantage over the tuned heuristic {verb} (slope {slope} per unit of "
              "shift size against each level's own reference gap, {interval}; {slope0} against the same pairs' gap without shift, "
              "{interval0}).",
    "changes": "Measured against each level's own reference gap, the trained policies' advantage over the tuned heuristic {verb} as {family} "
               "moved {direction} ({own}). Measured against the same pairs' gap without shift, it {verb0} ({nominal}). {verdict} At the "
               "outermost level the reference gap was {ratio} times its size without shift.",
    "one": "A change was established on one scale only. That does not show that the two scales differ, and we do not say that the "
           "advantage declined or rose.",
    "opposite": "The two scales established opposite changes, so we do not say that the advantage declined or rose.",
    "one scale under": "At the outermost level the advantage was established below {delta} on {scale} only, so H4b is not supported here.",
    "summary": "Of the {n} family-directions that ran, of nine planned, the advantage was established to decline in {down} and to rise in "
               "{up} (H4a). In {one} one scale alone established a change, and in {opposite} the two established opposite changes. H4b was "
               "supported for {h4b}. By category, {categories}.",
    "summary without": "Leaving out {held}, whose change may partly be built into the design (section 4.3), the advantage was established "
                       "to decline in {down} and to rise in {up} of {n}, in {one} one scale alone established a change, in {opposite} the "
                       "two established opposite changes, and H4b was supported for {h4b}. By category, {categories}.",
}
NOMINAL = "established ahead of the tuned heuristic"  # C2.2 keeps its words in S4
S4 = (("moved ahead from", "moved above the planner from"),
      ("was not established ahead at", "was not found above the planner at the 99.4% level at"),
      ("was established ahead at", "was found above the planner at the 99.4% level at"),
      ("the tuned heuristic was established ahead.", "the planner was found above the trained policy at the 99.4% level."),
      ("the trained policy was established ahead.", "the trained policy was found above the planner at the 99.4% level."),
      ("the trained policy ahead at", "the trained policy above the planner at"),
      ("the tuned heuristic ahead at", "the planner above the trained policy at"),
      ("neither arm ahead at", "neither arm above the other at"),
      ("two scales established opposite changes", "two scales found opposite changes at the 99.4% level"),
      ("one scale alone established a change", "one scale alone found a change at the 99.4% level"),
      ("the two established opposite changes", "the two found opposite changes at the 99.4% level"),
      ("established", "found at the 99.4% level"), ("the tuned heuristic", "the planner"))


def secondary(text, other):
    """S4's words for a sentence of 8.6 (W16, point 14): «established» and «ahead» are kept for the nominal comparison alone."""
    if other == "heuristic":
        return text
    text = text.replace(NOMINAL, "\0")
    for old, new in S4:
        text = text.replace(old, new)
    return "Secondary analysis: " + text.replace("\0", NOMINAL.replace("the tuned heuristic", "the planner"))


def factor(family, direction, x):
    if family == "d_L":
        return f"d_L = +{num(x)} days"
    return f"{family} = {num(location(family, direction, x))}"


def category_sentences(points, x, family, direction, ahead, last, supported, *, c21, boot=None, other="heuristic", voice=secondary):
    """8.6's sentence for the category, then the one for the outermost level and the one for H4b where they are not in it."""
    category, crossings = categorise(points, x, ahead, last == "above")
    words = {"family": FAMILIES[family], "direction": direction, "c21": c21, "first": num(points[0]), "delta": DELTA,
             "nominal": factor(family, direction, 0.0), "extreme": factor(family, direction, x[-1]),
             "s": ", ".join(factor(family, direction, s) for s in crossings)}
    name = "N, H4b" if category == "N" and supported else "R, no crossing" if category == "R" and not crossings else category
    if category == "B":
        words["ends"] = " to ".join("beyond the range" if e is None else factor(family, direction, e) for e in (boot["lo"], boot["hi"]))
        words["beyond"] = f"{100 * boot['beyond']:.1f}%"
    out = [WORDS[name].format(**words)]
    if last and category != "R":
        out.append(WORDS[f"last {last}"])
    if supported and category != "N":
        out.append(WORDS["H4b too"].format(**words))
    return [voice(s, other) for s in out] if voice else out


def tally(curves):
    """8.6's counts, which add up to the number of family-directions that ran."""
    joint = Counter(c.main.joint for c in curves if c.main.n)
    kinds = Counter(c.main.category or "none" for c in curves)
    parts = [f"{kinds['B']} showed a break-even within the range", f"{kinds['N']} none within the range",
             f"{kinds['R']} an advantage established at the outermost level but not without shift", f"{kinds['U']} no advantage at zero shift"]
    parts += [f"{kinds['Z']} no advantage at zero shift on the curve's own pairs"] if kinds["Z"] else []
    text = join([*parts, f"{kinds['M']} a non-monotone curve"])
    text += f", and {kinds['none']} had no pair left and so no result" if kinds["none"] else ""
    return {"n": len(curves), "down": joint["declined"], "up": joint["rose"], "one": joint["one"], "opposite": joint["opposite"],
            "h4b": sum(c.main.supported for c in curves), "categories": text}


def summary(curves, held):
    """8.6's summary, over all family-directions that ran and without those that move a held input (4.3)."""
    out = [WORDS["summary"].format(**tally(curves))]
    left = [c for c in curves if c.key in held]
    if left:
        names = join(f"{FAMILIES[c.family]} moved {c.direction}" for c in left)
        out.append(WORDS["summary without"].format(held=names, **tally([c for c in curves if c.key not in held])))
    return [secondary(s, curves[0].data.b) for s in out]


def record_of(sens, name):
    if name not in sens:
        raise R.Refused(f"7.8's record for {name} is needed in a sentence, and the configuration names no run that holds it")
    return sens[name]


def h2_sentences(heuristic, pto, sens):
    """13.2's sentences for H2. sens: 7.8's records, {"C2.1": {mde, power, n}, ...}."""
    arms = {"heuristic": (heuristic, "C2.1"), "pto": (pto, "C2.2")}
    tuned = {"heuristic": "the tuned heuristic", "pto": "the tuned planner"}
    short = {"heuristic": "the heuristic", "pto": "the planner"}
    lead = {arm: s.main.lead for arm, (s, _) in arms.items()}
    if "none" in lead.values():
        raise R.Refused("a comparison of H2 has no pair left, and 13.2 has no sentence for that")
    by = {kind: [arm for arm in arms if lead[arm] == kind] for kind in ("ahead", "behind", "neither")}
    if len(by["ahead"]) == 2:
        out = [WORDS["H2 holds"].format(**{arm: s.figures() for arm, (s, _) in arms.items()})]
    elif by["behind"]:
        by["behind"].sort(key=lambda arm: arms[arm][0].main.estimate)  # the larger lead first
        first = WORDS["H2 behind"].format(arms=" and ".join(tuned[arm] for arm in by["behind"]),
                                          figures="; ".join(arms[arm][0].figures(turned=True) for arm in by["behind"]))
        first += "".join(WORDS["H2 split"].format(arm=short[arm], figures=arms[arm][0].figures()) for arm in by["ahead"])
        first += "".join(WORDS["H2 behind one"].format(arm=short[arm], figures=arms[arm][0].figures()) for arm in by["neither"])
        out = [first + "."]
    else:
        name = "either tuned classical arm" if len(by["neither"]) == 2 else {**short, "heuristic": "the tuned heuristic"}[by["neither"][0]]
        first = WORDS["H2 unclear"].format(arm=name, figures="; ".join(arms[arm][0].figures() for arm in by["neither"]))
        out = [first + "".join(WORDS["H2 ahead of one"].format(arm=short[arm], figures=arms[arm][0].figures()) for arm in by["ahead"]) + "."]
    for arm, (s, name) in arms.items():
        taken = s.withdrawn()
        out += taken
        if s.main.equivalent:
            out.append(WORDS["equivalent"].format(arm=NAMES[arm], delta=DELTA))
        elif lead[arm] == "neither" and not (s.main.below.first and s.main.above.first):
            if not s.main.able:
                out.append(WORDS["no sensitivity"].format(arm=NAMES[arm], delta=DELTA) + " " + WORDS["too few"].format(n=s.main.n))
            elif not by["behind"]:  # else what the design could detect is in the table (W10, i)
                r = record_of(sens, name)
                out.append(WORDS["sensitivity"].format(arm=NAMES[arm], delta=DELTA, mde=f"{num(r['mde'])} with {r['n']} pairs",
                                                       power=f"{r['power']:.3f}"))
        out += s.flags()
    return out + could_not_check([i for s, _ in arms.values() for i in s.unchecked()], among=2)


def h1_sentences(studies, models, sens, why, gap_named):
    """13.2's sentences for H1 (W12), after those for H2. studies: {model: Study}, in the list's order; why: the reasons of a model
    without a pair; gap_named: whether the sentence before names the gap."""
    out = []
    empty = {m for m, s in studies.items() if s is None or not s.main.n}
    by = {kind: [m for m in studies if m not in empty and studies[m].main.lead == kind] for kind in ("ahead", "behind", "neither")}
    if len(by["ahead"]) == len(studies):
        out.append(WORDS["H1 holds"].format(models="; ".join(f"{models[m]['name']}, {models[m]['date']}" for m in studies)))
        for m in studies:
            out += remarks(studies[m], models[m]["name"])
        named = studies
    else:
        for m in sorted(by["behind"], key=lambda m: studies[m].main.estimate):
            out.append(WORDS["H1 behind"].format(model=models[m]["name"], date=models[m]["date"], figures=studies[m].figures(turned=True)))
            out += remarks(studies[m], models[m]["name"])
        for m in by["neither"]:
            s, name = studies[m], models[m]["name"]
            settled = s.main.below.first and s.main.above.first  # 7.6's sentence, or W20's on it, takes the place of the clause
            clause = ""
            if s.main.able and not settled:
                r = record_of(sens, m)
                clause = "; " + (WORDS["six"] if r["n"] == 6 else WORDS["detect"].format(mde=f"{num(r['mde'])} with {r['n']} pairs"))
            out.append(WORDS["H1 unclear"].format(model=name, clause=clause))
            if not s.main.able:
                out[-1] += " " + WORDS["too few"].format(n=s.main.n)
            out += remarks(s, name)
        named = by["behind"] + by["neither"]
        out += [WORDS["H1 none"].format(model=models[m]["name"], reasons=join(why[m])) for m in studies if m in empty]
    out += could_not_check([i for m in studies if m in named for i in studies[m].unchecked()], among=len(named))
    if not gap_named:
        i = next((i for i, s in enumerate(out) if "more of the gap" in s), None)
        if i is not None:
            out[i] = out[i].replace("more of the gap", "more of " + GAP, 1)
    return out


def remarks(study, name):
    """What follows a sentence on one model: W20, practical equivalence, the flags."""
    return [*study.withdrawn(), *([WORDS["equivalent"].format(arm=name, delta=DELTA)] if study.main.equivalent else []), *study.flags()]


SERVED = ("its episodes could not be made again", "it was no longer served")  # W2: only a decision can say either


def reasons(data, causes, said):
    """W2's reasons why a comparison has no pair, every one that holds for at least one pair (point 6). causes: {pair: (cause,
    decision or None)} of the second arm's missing episodes; said: {decision: its own reason, if it is one of SERVED}."""
    found, decisions = set(), {}
    for i, pair in enumerate(data.pairs):
        if pair in causes:
            cause, d = causes[pair]
            if d in said:
                found.add(said[d])
            elif d:
                decisions[d] = None
            if cause in ("not-run", "budget-stop"):
                found.add("the budget ran out")
            elif cause == "programming-error":
                found.add("its episodes were lost to a programming error")
            elif not d:
                found.add("its episodes failed twice")
        if np.isnan(data.profit[data.a][i]).all() or np.isnan(data.naive[i]).any() or np.isnan(data.oracle[i]).any():
            found.add("episodes of the trained policies or of the reference arms were missing on its pairs")
        elif (data.oracle[i] - data.naive[i] <= 0).any():
            found.add("the reference gap was not above zero on its pairs")
    order = [*SERVED, "the budget ran out", "its episodes failed twice", "its episodes were lost to a programming error", "a decision",
             "episodes of the trained policies or of the reference arms were missing on its pairs",
             "the reference gap was not above zero on its pairs"]
    if decisions:
        found.add("a decision")
    return [f"a decision left its episodes out ({', '.join(decisions)})" if r == "a decision" else r for r in order if r in found]


def title(c21, c22, models, needs_h1=TITLE_NEEDS_H1):
    """13.4: whether a title may say that training beats tuning, and that it beats prompting (W23)."""
    h2 = c21.main.lead == c22.main.lead == "ahead"
    none_ahead = all(s is None or s.main.lead != "behind" for s in models.values())
    if needs_h1:
        prompting = all(s is not None and s.main.lead == "ahead" for s in models.values())
    else:
        prompting = all(s is not None and s.main.able for s in models.values())
    return {"tuning": h2 and none_ahead, "prompting": h2 and none_ahead and prompting}


# ------------------------------------------------------------------------------------- 7.8: what H2 and H1 can detect
def detectable_h2(sigma, n=120):
    """H2's minimum detectable difference, and the power of its equivalence test at a true difference of zero."""
    z = norm.ppf(1 - ALPHA["H2"])
    return float((z + norm.ppf(0.80)) * sigma / math.sqrt(n)), max(0.0, float(2 * norm.cdf(DELTA * math.sqrt(n) / sigma - z) - 1))


def detectable_h1(sigma, n):
    """None at six pairs: there the test rejects only if all six differences have one sign."""
    return None if n <= 6 else 2.80 * sigma / math.sqrt(n)


def sensitivity(d, family, n=120):
    """7.8's record from the dev pairs' differences d: the estimate, with the table over sigma that it is marked on."""
    if len(d) < 2:
        raise R.Refused(f"7.8's standard deviation needs two differences, and the runs given hold {len(d)}")
    sigma, grid = float(np.std(d, ddof=1)), (0.05, 0.10, 0.15, 0.20, 0.30)

    def row(s):
        mde, power = detectable_h2(s, n) if family == "H2" else (detectable_h1(s, n), None)
        return {"sigma": s, "mde": mde, "power": power}
    return {**row(sigma), "n": n, "dev_pairs": len(d), "table": [row(s) | {"estimate": s == sigma} for s in sorted({*grid, sigma})]}


def dev_differences(rows, other):
    """The paired differences ppo minus other on dev pairs, and the pairs that are out because their gap is 0 or less (5.4). Each
    episode of a prompted model is a pair, whatever its attempt."""
    if any(r["world_family"] != "dev" for r in rows):
        raise R.Refused("7.8's records read dev worlds only")
    found, trials = {}, []
    for r in rows:
        k = (r["arm"], r["world_id"], r["eval_seed"], r["train_seed"])
        if r["arm"] == other and R.calls_model(other):
            trials.append(r)
        elif k in found:
            raise R.Refused(f"{R.show(k)} was played twice in the runs given")
        else:
            found[k] = r["profit"]
    trials = trials or [{"world_id": k[1], "eval_seed": k[2], "profit": v} for k, v in found.items() if k[0] == other]

    def profit(*k):
        if k not in found:
            raise R.Refused(f"the dev runs given hold no record of {R.show(k)}")
        return found[k]

    out, gone = [], {}
    for r in trials:
        place = r["world_id"], r["eval_seed"]
        naive, oracle = profit("naive", *place, None), profit("oracle", *place, None)
        if oracle <= naive:
            gone[f"{place[0]}/{place[1]}"] = None
        else:
            out.append(float((np.mean([profit("ppo", *place, k) for k in R.PPO_SEEDS]) - r["profit"]) / (oracle - naive)))
    return out, list(gone)


# --------------------------------------------------------------------------------------- from records to results
@dataclass
class Results:
    studies: dict = field(default_factory=dict)    # comparison: Study
    curves: dict = field(default_factory=dict)     # other arm: {family and direction: Curve}
    verdicts: dict = field(default_factory=dict)   # family: supported, or not and why
    sentences: list = field(default_factory=list)  # {place, text}
    used: set = field(default_factory=set)         # the runs whose records enter a result
    title: dict = field(default_factory=dict)
    sens: dict = field(default_factory=dict)       # 7.8's records, printed beside H2 and H1


def gather(c, a, b, pairs, worlds, used, names):
    """The two arms and the anchors on these pairs. worlds: for each level {base world ID: world ID}; its shift size is the key."""
    where = [[(world[base], seed) for world in worlds.values()] for base, seed in pairs]

    def values(arm, what="profit"):
        seeds = R.PPO_SEEDS if arm == "ppo" else (None,)
        keys = [[[(arm, *place, k) for k in seeds] for place in row] for row in where]
        used.update(c.records[k]["run_id"] for row in keys for cell in row for k in cell if k in c.records)
        own = np.array([[[c.missing.get(k, (None,))[0] == "programming-error" for k in cell] for cell in row] for row in keys], bool)
        found = np.array([[[c.records[k][what] if k in c.records else np.nan for k in cell] for cell in row] for row in keys], float)
        return found.reshape(len(pairs), len(worlds), -1), own.reshape(len(pairs), len(worlds), -1)

    profit, own = zip(*(values(arm) for arm in (a, b)), strict=True)
    naive, oracle, bound = (values(arm, what)[0][..., 0] for arm, what in
                            (("naive", "profit"), ("oracle", "profit"), ("hindsight", "hindsight_bound")))
    return Data(a, b, pairs, dict(zip((a, b), profit, strict=True)), dict(zip((a, b), own, strict=True)), naive, oracle, bound,
                np.array(list(worlds), float), names)


def base_pairs(c, block, arms):
    """The planned pairs of these arms in a block, in the free regime without shift: the worlds without a base world, whatever
    their family (P_test, P_LLM; D-0308, V4)."""
    return sorted({(e["world_id"], e["eval_seed"]) for x in c.log.lines[block] if x["arm"] in arms for e in x["episodes"]
                   if e["base_world_id"] is None})


def results(c, families, sens=None):
    """Every test of these families, from checked records. Refuses while a stop is open or a block that it reads is not closed."""
    if c.open:
        x = c.open[0]
        raise R.Refused(f"{len(c.open)} open stops; the first is stop {x['stop']} at {', '.join(x['episodes'])}: {x['what']} (7.1)")
    for b in blocks(families):
        if c.closed.get(b, "it was not checked"):
            raise R.Refused(f"block {b} is not closed: {c.closed.get(b, 'it was not checked')} (10.3)")
    config, sens = c.log.config, sens or {}
    res = Results(sens=sens)
    models = config["models"]
    names = {arm: m["name"] for arm, m in models.items()}

    def study(name, a, b, pairs, alpha):
        data = gather(c, a, b, pairs, {0.0: {w: w for w, _ in pairs}}, res.used, names)
        res.studies[name] = compare(data, alpha)
        return res.studies[name]

    def say(place, texts):
        res.sentences += [{"place": place, "text": t} for t in texts]

    def rest(family, found, cut=False):
        """H3 and H5. 13.2 has no sentence for their results, so what is written is what follows one."""
        res.verdicts[family] = standing(found.values(), cut)
        for name, s in found.items() if not res.verdicts[family].startswith("descriptive") else ():
            say(f"{family} {name}", after(s))

    if "H2" in families or "H4" in families:
        c21, c22 = (study(n, "ppo", arm, base_pairs(c, 1, ("ppo", arm)), ALPHA["H2"]) for n, arm in (("C2.1", "heuristic"), ("C2.2", "pto")))
    if "H2" in families:
        say("H2", h2_sentences(c21, c22, sens))
        res.verdicts["H2"] = verdict([c21, c22])
    if "H1" in families:
        found = {m: study(f"C1 {m}", "ppo", m, base_pairs(c, 3, (m,)), ALPHA["H1"]) for m in config["h1"]}
        why = {m: reasons(s.data, causes(c, m, s.data.pairs), told(config)) for m, s in found.items() if not s.main.n}
        first = res.sentences[0]["text"] if res.sentences else ""
        say("H1", h1_sentences(found, models, sens, why, gap_named=GAP in first))
        res.verdicts["H1"] = verdict(found.values())
        if "H2" in families:
            res.title = title(c21, c22, found)
    if "H3" in families:
        rest("H3", {n: study(n, *H3[n], base_pairs(c, 3, (H3[n][1],)), alpha_h3(config["h3"])) for n in config["h3"]}, config["h3_descriptive"])
    if "H4" in families:
        for other, nominal in (("heuristic", c21), ("pto", c22)):
            res.curves[other] = {}
            for family, direction in DIRECTIONS:
                found = shift_worlds(c, family, direction)
                if found:
                    pairs, worlds = found
                    x = curve(gather(c, "ppo", other, pairs, worlds, res.used, names), nominal, family, direction)
                    res.curves[other][x.key] = x
                    say(f"H4 {other} {x.key}", x.sentences())
            say(f"H4 {other} summary", summary(list(res.curves[other].values()), config["held"]))
        ran = list(res.curves["heuristic"].values())
        res.verdicts["H4"] = f"supported for {sum(x.main.supported for x in ran)} of the {len(ran)} family-directions that ran"
    if "H5" in families:
        pairs, against = base_pairs(c, 6, ("sft-small",)), {"C5.1": "sft-base", **{f"C5.2 {m}": m for m in config["h1"]}}
        rest("H5", {n: study(n, "sft-small", b, pairs, ALPHA["H5"]) for n, b in against.items()})
    return res


def standing(studies, cut=False):
    """Section 1 on H3 and H5: descriptive if 10.9 made the family so, or if the pairs on its list are too few for its tests to
    reject. Pairs lost later do not change it (W11)."""
    studies = list(studies)
    few = [len(s.data.pairs) for s in studies if not could_reject(len(s.data.pairs), s.alpha)]
    if cut or few:
        return "descriptive (10.9)" if cut else f"descriptive: with {min(few)} pairs planned, its tests could not reject (section 1)"
    return verdict(studies)


def after(study):
    """What follows a result that 13.2 has no sentence for: W11, W20, practical equivalence, the flags and event 2917's sentences."""
    few = [WORDS["too few"].format(n=study.main.n)] if study.main.n and not study.main.able else []
    return [*few, *remarks(study, study.name(study.data.b)), *could_not_check(study.unchecked())]


def verdict(studies):
    """A family is supported if the first arm is ahead in every comparison on its list (section 1; W2)."""
    studies = list(studies)
    if not studies:
        raise R.Refused("a family without a comparison has no result")
    says = {"behind": "is ahead", "neither": "is not distinguished", "none": "has no pair left"}
    lacking = [f"{s.name(s.data.b)} {says[s.main.lead]}" for s in studies if s.main.lead != "ahead"]
    return f"not supported: {join(lacking)}" if lacking else "supported"


def causes(c, arm, pairs):
    return {pair: c.missing[arm, *pair, None] for pair in pairs if (arm, *pair, None) in c.missing}


def told(config):
    return {d["id"]: d["reason"] for d in config["decisions"] if d.get("reason") in SERVED}


def shift_worlds(c, family, direction):
    """The base pairs of a family-direction's levels on block 4's list, and {shift size: {base world ID: world ID}} from 0 on."""
    levels, pairs = {}, set()
    for e in (e for x in c.log.lines[4] if x["arm"] in ("ppo", "heuristic", "pto") for e in x["episodes"]):
        if e["shift_family"] == family and e["variant"] is None:
            way, size = shift_size(family, e["shift_level"])
            if way == direction:
                levels.setdefault(size, {})[e["base_world_id"]] = e["world_id"]
                pairs.add((e["base_world_id"], e["eval_seed"]))
    if not pairs:
        return None
    bases = {w for w, _ in pairs}
    if any(found.keys() != bases for found in levels.values()):
        raise R.Refused(f"the list has {family} {direction} at some level for some test worlds only (8.4)")
    return sorted(pairs), {0.0: {w: w for w in bases}} | dict(sorted(levels.items()))


# ------------------------------------------------------------------------------------------------------- output
def share(p):
    return "" if p is None else f"{p:.5f}"


def study_row(family, name, s, o, how=MAIN, sens=None):
    """One row of the results table. Every number is printed here, so the paper prints what the run produced."""
    row = {"family": family, "comparison": name, "how": how.name, "first": s.data.a, "second": s.data.b, "alpha": f"{s.alpha:.7f}", "pairs": o.n,
           "result": {"ahead": f"{s.data.a} ahead", "behind": f"{s.data.b} ahead", "neither": "not distinguished", "none": "no result"}[o.lead],
           "mark": mark(o)}
    digits = 1 if how.scale == "raw" else 3
    if o.n:
        row |= {"difference": num(o.estimate, digits), "interval": span(o.ends, digits) if o.ends else "", "practically_equivalent": o.equivalent}
        for side, t in (("ahead", o.up), ("behind", o.down), ("below_delta", o.below), ("above_minus_delta", o.above)):
            row |= {f"p_{side}": share(t and t.p), f"p_{side}_own_errors": share(t and t.own)}
        row["interval_own_errors"] = "; ".join(f"{arm}: {span(e, digits)}" for arm, e in o.own_ends.items())
    if sens:  # 7.8
        row |= {"detectable": "" if sens["mde"] is None else num(sens["mde"]), "detectable_pairs": sens["n"],
                "equivalence_power": "" if sens["power"] is None else f"{sens['power']:.3f}"}
    return row


def curve_row(x, o, how=MAIN):
    nominal = mark(o.nominal) and f"without shift: {mark(o.nominal)}"
    row = {"family": "H4", "against": x.data.b, "curve": x.key, "how": how.name, "alpha": f"{ALPHA['H4']:.7f}", "pairs": o.n,
           "mark": "; ".join(filter(None, (mark(o), "" if how.profit else nominal)))}
    if o.n:
        row |= {"H4a": o.joint, "H4b": "" if not o.under else "supported" if o.supported else "not supported", "category": "" if not o.under else o.category}
        for scale, slope, f, r in zip(("own", "nominal"), o.slope, o.falls, o.rises, strict=False):
            row |= {f"slope_{scale}": num(slope, 4), f"p_falls_{scale}": share(f.p), f"p_falls_{scale}_own_errors": share(f.own),
                    f"p_rises_{scale}": share(r.p), f"p_rises_{scale}_own_errors": share(r.own)}
        row |= {f"outermost_{scale}": num(v) for scale, v in zip(("own", "nominal"), o.outer, strict=False)}
        for label, t in (*zip(("under_delta_own", "under_delta_nominal"), o.under, strict=False), ("above_zero", o.above), ("below_zero", o.below)):
            row |= {f"p_{label}": share(t and t.p), f"p_{label}_own_errors": share(t and t.own)}
        for i, (what, digits) in enumerate((("slope_own", 4), ("slope_nominal", 4), ("outermost_own", 3), ("outermost_nominal", 3))):
            for tail, found in (("", {"": (*o.ends, *o.outer_ends)}), ("_own_errors", o.own_ends)):
                row[f"interval_{what}{tail}"] = "; ".join(f"{arm}: {span(e[i], digits)}".removeprefix(": ") for arm, e in found.items() if i < len(e))
        if o.under:
            row["crossings"] = "; ".join(factor(x.family, x.direction, s) for s in o.crossings) + (
                " (not established)" if o.category == "U" and o.crossings else "")  # 8.5
            row["category_on_the_nominal_scale"] = categorise(o.level0, o.x, o.nominal.lead == "ahead", o.last == "above")[0]
    return row


def point_rows(x):
    """8.4: each level's mean difference on both scales with its unadjusted 95% interval, and how the reference gap moves."""
    if not x.main.n:
        return []
    s = scored(x.data)
    gap = (x.data.oracle - x.data.naive)[s.ok]
    return [{"against": x.data.b, "curve": x.key, "level": j, "factor": factor(x.family, x.direction, size), "pairs": x.main.n,
             "own": num(s.own[:, j].mean()), "own_95": span(ends(s.own[:, j], POINTS)),
             "nominal": num(s.nominal[:, j].mean()), "nominal_95": span(ends(s.nominal[:, j], POINTS)),
             "mean_gap": num(gap[:, j].mean(), 1), "mean_ratio": num((gap[:, j] / gap[:, 0]).mean()), "largest_ratio": num((gap[:, j] / gap[:, 0]).max()),
             "ratio_of_sums": num(gap[:, j].sum() / gap[:, 0].sum())} for j, size in enumerate(x.data.x)]


def write(res, c, inputs, out, constructed=False):
    """The run's files. The family's verdict comes first in the table, so a result against the hypothesis is its first row."""
    held = set(c.log.config.get("sensitivity_runs", [])) if res.sens else set()
    if held - set(inputs):
        raise R.Refused(f"{min(held - set(inputs))} holds 7.8's records, and it is not an input (7.1)")
    others = R.other_runs(c, res.used, set(inputs) - held)
    beside = {n: record_of(res.sens, n.removeprefix("C1 ")) for n in res.studies if n[1] in "12" and f"H{n[1]}" in res.verdicts}
    confirmatory = {f for f, v in res.verdicts.items() if not v.startswith("descriptive")}
    out, prefix = Path(out), "constructed_" if constructed else ""
    (out / "tables").mkdir(parents=True, exist_ok=True)

    def table(name, rows):
        if rows:
            with open(out / "tables" / f"{prefix}{name}.csv", "w", newline="") as f:
                w = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)))
                w.writeheader()
                w.writerows(rows)

    def dump(name, what):
        (out / f"{prefix}{name}.json").write_text(as_json(what))

    def hows(x):
        return [(h, o) for h, o in ((How("second seed"), x.second), *((h, x.reruns.get(h.name)) for h in RERUNS)) if o]

    claims, rows, reruns = {}, [], []
    for family, words in res.verdicts.items():
        rows.append({"family": family, "comparison": "verdict", "result": words})
        claims[f"{family}.verdict"] = words
        for name, s in res.studies.items():
            home = f"H{name[1]}"
            if family != (home if home in res.verdicts else "H4"):  # without H2, its two comparisons are H4's condition 1
                continue
            rows.append(study_row(family, name, s, s.main, sens=beside.get(name)))
            reruns += [study_row(family, name, s, o, how) for how, o in hows(s)]
            claims |= {f"{name}.pairs": str(s.main.n)}
            if s.main.n:
                claims |= {f"{name}.difference": num(s.main.estimate), f"{name}.interval": span(s.main.ends), f"{name}.level": level(s.alpha),
                           f"{name}.p_ahead": share(s.main.up.p), f"{name}.p_behind": share(s.main.down.p)}
    curves = [x for found in res.curves.values() for x in found.values()]
    for x in curves:
        if x.main.n:
            stem = f"H4.{x.data.b}.{x.key.replace(' ', '.')}"
            claims |= {f"{stem}.pairs": str(x.main.n), f"{stem}.category": x.main.category, f"{stem}.H4a": x.main.joint,
                       f"{stem}.H4b": "supported" if x.main.supported else "not supported"}
            claims |= {f"{stem}.slope_{s}": num(v, 4) for s, v in zip(("own", "nominal"), x.main.slope, strict=True)}
            claims |= {f"{stem}.interval_{s}": span(e, 4) for s, e in zip(("own", "nominal"), x.main.ends, strict=True)}
    table("confirmatory", rows)
    table("reruns", reruns + [curve_row(x, o, how) for x in curves for how, o in hows(x)])
    table("curves", [curve_row(x, x.main) for x in curves])
    table("curve_points", [r for x in curves for r in point_rows(x)])
    table("curve_counts", [r for other, found in res.curves.items() for r in count_rows(other, found, c.log.config["held"])])
    both = [(n, s) for n, s in res.studies.items()] + [(f"H4 {x.data.b} {x.key}", x) for x in curves]
    table("pairs_left_out", [{"comparison": n, "analysis": h.name} | r for n, s in both for h in (MAIN, *RERUNS)
                             if h is MAIN or h.scale in ("NS_h", "share") for r in left_out(s.data, h)])
    table("pairs_with_fewer_seeds", [{"comparison": n} | r for n, s in both for r in s.fewer_seeds])
    table("training_seeds", [
        {"comparison": n, "what": what, **{str(k): num(t, 4 if "slope" in what else 3) for k, t in zip(R.PPO_SEEDS, v, strict=True)},
         "above_zero": int((v > 0).sum()) if what.startswith("T_k") else ""}
        for n, s in both if s.data.a == "ppo" and s.main.n for what, v in s.seed_values().items()])
    table("other_official_runs", others)
    table("records_not_used", unused_records(c))
    made = [s for n, s in res.studies.items() if s.main.n and (f"H{n[1]}" in confirmatory or n[1] == "2")]
    dump("sentences", res.sentences)
    dump("claims", claims)
    dump("checks", R.report(c, expected(c)))
    dump("result", {"metrics": {"comparisons_with_a_test": len(made) + 2 * sum(bool(x.main.n) for x in res.curves.get("heuristic", {}).values())},
                    "planned": planned(len(c.log.config["h1"]), 0 if res.verdicts.keys() - confirmatory >= {"H3"} else len(c.log.config["h3"]),
                                       "H5" in confirmatory), "verdicts": res.verdicts,
                    "title": res.title, "last_event": c.log.last, "inputs": sorted(inputs)})


def count_rows(other, found, held):
    """8.6's counts over all family-directions that ran, without the held ones, and in 8.3's groups (D-0271)."""
    away = [f"{FAMILIES[x.family]} moved {x.direction}" for k, x in found.items() if k in held]
    keys = {"all": tuple(found), **({f"without {join(away)}": [k for k in found if k not in held]} if away else {}), **GROUPS}
    return [{"against": other, "group": g} | tally([x for k, x in found.items() if k in own])
            | {"note": f"lead time up is {WORDS['d_L up']}" if g == "visible at day 0" and "d_L up" in found else ""} for g, own in keys.items()]


def as_json(what):
    return json.dumps(what, indent=1, default=lambda v: sorted(v, key=str) if isinstance(v, set) else str(v)) + "\n"


def unused_records(c):
    """7.1: a finished record that is not the one that counts, beside the one that is, with its run and status. Never a claim."""
    out = []
    for k, tried in c.attempts.items():
        anchors = [c.records.get((arm, k[1], k[2], None)) for arm in ("naive", "oracle")]
        for t in tried:
            if k in c.records and t["record"] and t["record"] is not c.records[k] and all(anchors):
                low, gap = anchors[0]["profit"], anchors[1]["profit"] - anchors[0]["profit"]
                ns = [num((r["profit"] - low) / gap) if gap > 0 else "undefined" for r in (t["record"], c.records[k])]
                out.append({"episode": R.show(k), "run_id": t["run"].id, "status": t["run"].status, "NS": ns[0], "NS_that_counts": ns[1]})
    return out


def expected(c):
    n = c.log.config.get("counts")
    return R.expected_counts(**n) if n else None


def read_sensitivity(log, folder, constructed=False):
    """7.8's records, from the runs that the configuration names, each file as the ledger has it."""
    out = {}
    for run in log.config.get("sensitivity_runs", []):
        file = Path(folder) / run / f"{'constructed_' if constructed else ''}sensitivity.json"
        filed = [e["data"]["files"].get(file.name, {}).get("sha") for e in log.of("run_end") if e["data"]["run_id"] == run and e["data"]["exit"] == 0]
        if not file.is_file() or filed != [R.sha(file)]:
            raise R.Refused(f"{file} is absent, or is not the file that the ledger has for {run}")
        out |= R.evidence([json.loads(file.read_text())], file, constructed)[0]
    return out


# ------------------------------------------------------------------------------------------------- command line
def main(argv=None, constructed=False):
    """constructed: a test's own call on constructed files. What it writes is marked, so the harness finds no claim in it."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("mode", choices=("checks", "tests", "sensitivity"))
    p.add_argument("--ledger", required=True, type=Path)
    p.add_argument("--runs", required=True, type=Path)
    p.add_argument("--families", default="", help="for tests and sensitivity, such as H2,H1")
    p.add_argument("--blocks", default="", help="for checks, such as 1,3")
    a = p.parse_args(argv)
    env = {k: os.environ.get(f"HARNESS_{k}", "") for k in ("RUN_KIND", "RUN_DIR", "RUN_ID", "CONFIG", "INPUTS")}
    if env["RUN_KIND"] != "analysis":
        raise R.Refused("official records are read only by a run of kind analysis (10.3)")
    families, inputs = [f for f in a.families.split(",") if f], [i for i in env["INPUTS"].split(",") if i]
    if set(families) - READS.keys() or a.mode != "checks" and not families:
        p.error(f"--families takes one or more of {', '.join(READS)}")
    out, prefix, extra = Path(env["RUN_DIR"]), "constructed_" if constructed else "", {"constructed": True} if constructed else {}
    config = R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]
    if a.mode == "sensitivity":
        rows = R.dev_records(a.ledger, a.runs, inputs, constructed)
        out.joinpath(f"{prefix}sensitivity.json").write_text(as_json(sensitivity_records(rows, families, config) | extra))
        return
    log = R.load(a.ledger, a.runs, config, until=env["RUN_ID"], constructed=constructed)
    if a.mode == "checks":
        c = R.check(log, [int(b) for b in a.blocks.split(",") if b] or sorted(log.lines))
        out.joinpath(f"{prefix}checks.json").write_text(as_json(R.report(c, expected(c)) | extra))
        print(f"{len(c.open)} open stops; " + "; ".join(f"block {b}: {why or 'closed'}" for b, why in c.closed.items()))
        return
    c = R.check(log, blocks(families))
    write(results(c, families, read_sensitivity(log, a.runs, constructed)), c, inputs, out, constructed)


def sensitivity_records(rows, families, config):
    out = {}
    if "H2" in families:
        for name, other in (("C2.1", "heuristic"), ("C2.2", "pto")):
            d, gone = dev_differences([r for r in rows if r["arm"] in ("naive", "oracle", "ppo", other)], other)
            if len(d) + len(gone) != 30:
                raise R.Refused(f"7.8 takes the 30 evaluator pairs, and the runs given hold {len(d) + len(gone)} for {name}")
            out[name] = sensitivity(d, "H2") | {"left_out": gone}
    if "H1" in families:
        for m in config["h1"]:
            d, gone = dev_differences([r for r in rows if r["arm"] in ("naive", "oracle", "ppo", m)], m)
            out[m] = sensitivity(d, "H1", config["p_llm"]) | {"left_out": gone}
    return out


if __name__ == "__main__":
    try:
        main()
    except R.Refused as e:
        sys.exit(f"refused: {e}")
