"""The confirmatory analysis: protocol 7.2 to 7.8 and 8.4 to 8.6, and the sentences of 13.2 and 13.4 that they decide.

"W n" is an item of docs/review_responses/T3.7b-words.md (D-0306) and "point n" one of events 2874 and 2876. Which
episodes count is analysis/records.py's. The expected answers of the tests are in docs/review_responses/T3.7b-expected.md.

Always under ./h run exec --kind analysis --inputs R-...,R-... --config <file>.json (records.py says what the file holds):
  python -m analysis.confirm checks      --ledger <events.jsonl> --runs <folder> --blocks 1,3
  python -m analysis.confirm tests       --ledger <events.jsonl> --runs <folder> --families H2,H1
  python -m analysis.confirm sensitivity --ledger <events.jsonl> --runs <folder> --families H2
checks prints no score. tests refuses while a stop is open or a block that it reads is not closed, and then writes nothing.

What this code cannot see, and a person checks before a run of it is cited:
  - that each decision the configuration names says what the configuration takes from it, with the reviews and the approval of Hari that
    7.1 and 10.6 ask for: the stops, the stale and the standing runs (all of them), the numbers of T4.3, 8.2 and 8.7, and the cuts, which
    are family-directions and a descriptive H3; and that each cut came in time (10.9);
  - that `models` holds the frozen hashes, and which pairs the lists hold (10.10);
  - that the integrity-auditor held every note against the files of the run it cites, and what its report on a declared family shows;
  - that Hari's answer in a note after a budget stop raised the cap, and by how much, and the rule for the caps of the lines (10.5);
  - that the decision behind 7.8's figures holds them, and was filed before the first official run;
  - that the decision in a later closing note's `after=` says what it corrects and whether a score had been read, with Hari's approval if so;
  - that a run in the mode checks came before the first run in the mode tests;
  - that each second count behind `recount` and `recount_models` agrees with the first (D-0345, point 3);
  - that the decision behind an episode in `above_bound` names the cause and says what becomes of the bound (E26 in event 3453), and that the one behind an episode
    in `above_bound_first_note` is the decision of its repair (T3.7e, E47);
  - that the decision behind `held_fault` says how far the fault reaches and, for P42 and for a count of held-input days that alone is wrong, that the
    recorded observations of the named episodes were looked at and were right (events 3588 and 3706);
  - that the decisions behind `versions`, `attempts`, `training_runs`, `recorded`, `normaliser`, `c_run` and `held_days` hold what the configuration takes
    from them, and that `attempts` names every run of kind tune that is no attempt, the guard's among them (4.2, 9.5);
  - that the policies' frozen layout is the shared per-SKU one, in which P42 moves no input that the design holds (4.3, 7.5).

One run makes the whole of what 7.7 asks for: main hands the checked records of closed blocks to the modules at the end of this file, and each adds its
part. analysis/describe.py (T3.7d) has 7.3's summaries, 7.4's second list, S1 to S3, S6 to S9, 4.3's sentences beside C2.1, 5.4's small gaps and 13.5's
sentences on the pilot. analysis/products.py (T3.7e) has what reads single products: S10 to S14 with 5.6's figures, both of 5.4's lists of what D is made of,
and the bound of one SKU (D-0345, point 4). What a person checks for these parts beside the points above stands in its own docstring. analysis/elasticity.py
(T3.7f) has 13.5's rule on assumed elasticities: the abstract's sentence, 8.6's reading note, and the figures and sentences beside H2.

Not here, and whose it is:
  - T3.7a, before the freeze: S15; the check that the two unit-cost directions are identical, with its stop, and the sentence that they are
    not two pieces of evidence; a model that still counts as ahead after a repair of its arm (4.5); and what is worked out from frozen
    files by their hash, never copied from T2.6's record: 3.5's labels on the spread, 8.6's use of them, the truncated masses;
  - T6.3: S4's robustness curves, the transfer gap, the language-model transfer set, 8.6's text on the unit cost with its figures, and the
    shares of untrained inputs;
  - T7.2: 7.5's count of secondary intervals, and the figures. T7.3: what section 1 has the paper say beside H1, H3 and H5;
  - in no task's text: 8.6's sentence on the books' elasticity, and 8.4's other figures for each level (the hindsight bound's, the ceiling's).
"""
import argparse
import csv
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, field, replace
from functools import cached_property, lru_cache
from itertools import product
from pathlib import Path
from typing import NamedTuple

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
TEST_WORLDS, TEST_SEEDS = 12, 10  # 7.1: the pairs of P_test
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
    A flipped mean counts as equal to the observed one within 1e-12 of the mean size of the values tested, d less null."""
    d = np.asarray(d, float)
    d = settled(d - null, np.abs(d) + abs(null))
    flips, extra = vectors(len(d), seed)
    if stat == "mean":
        excess = -2 * (flips @ d) / len(d)  # a vector's mean minus the observed one
    else:
        parts = [trim_mean((1 - 2 * f) * d, 0.25, axis=1) for f in np.array_split(flips, len(flips) // 10_000 + 1)]
        excess = np.concatenate(parts) - trim_mean(d, 0.25)
    tie = TIE * np.abs(d).mean()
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


# --------------------------------------------------------------------------------- 5.4, S5 and 7.1: the scores
OWN, REMOVED = R.OWN, R.REMOVED  # the two causes in 10.3's closing note that 7.1 has a condition for
LOW, HIGH = "lowest", "highest"


class Way(NamedTuple):
    """What goes back into a further test of 7.1 and 10.4."""
    own: tuple = ()      # the arms whose own errors are scored at their lowest NS
    files: tuple = ()    # (arm, level, LOW or HIGH): the episodes whose file somebody removed, and at which NS of their arm
    known: bool = False  # the episodes missing for another cause whose result is still on file, at that result


@dataclass
class Data:
    """Two arms on the same pairs, at one level or along a curve. A missing value is NaN."""
    a: str                  # the arm named first; a difference is a minus b
    b: str
    pairs: list             # the planned ones, (base world ID, evaluation seed), in that order (W8)
    profit: dict            # arm: (pairs, levels, training seeds)
    cause: dict             # arm: the same shape, why an episode is missing in 10.3's words, "" where none is
    naive: np.ndarray       # (pairs, levels), as the next two
    oracle: np.ndarray
    hindsight: np.ndarray   # its bound
    x: np.ndarray           # the shift size of each level
    names: dict = field(default_factory=dict)  # arm: how a sentence names it
    no_bound: str = ""      # why no figure may read the hindsight bound, as no_bound() has it
    top: str = "oracle"     # the arm that ends the gap: hindsight, with its bound, under 5.4's fallback
    decided: dict = field(default_factory=dict)  # arm: the shape of cause, the decision behind a removed file
    known: dict = field(default_factory=dict)    # arm: [((pair, level, training seed), profit)], results still on file of missing episodes (7.1, 10.4)

    own = property(lambda s: {arm: cause == OWN for arm, cause in s.cause.items()})
    removed = property(lambda s: {arm: cause == REMOVED for arm, cause in s.cause.items()})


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
    beside: bool = False     # printed beside the others and not compared
    only: str | None = None  # with fill: the one arm whose own errors are filled in, and nothing else (7.6)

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
    if how.scale == "NS_h" and data.top == "hindsight":
        return False  # 7.5: under the fallback the main analysis has this normaliser already
    lacks = {arm: np.isnan(p[defined(data)]).any() for arm, p in data.profit.items()}
    if how.ten:
        return any(lacks[arm] for arm, p in data.profit.items() if p.shape[2] > 1)
    return any(lacks.values()) if how.fill else True


def settled(value, size):
    """What rounding leaves of zero is zero: it has the same sign on many pairs, and 7.2's test would take it for a difference. size: the sum
    of the absolute values that it comes from."""
    return np.where(np.abs(value) <= TIE * size, 0.0, value)


def over_pairs(d, stat="mean"):
    """The estimate of 7.2: the mean, or the interquartile mean, over the pairs of differences or slopes that are settled each by itself."""
    return settled(np.nanmean(d, 0) if stat == "mean" else trim_mean(d, 0.25), np.nanmean(np.abs(d), 0))


def by_seed(ns, other):
    """Each training seed's NS (on the last axis) minus the other arm's."""
    return settled(ns - np.nanmean(other, -1, keepdims=True), np.abs(ns) + np.nanmean(np.abs(other), -1, keepdims=True))


def lowest(data):
    """For each arm and level the lowest NS of any of its completed episodes on the planned pairs with a gap there, over all its
    training seeds (7.1). It is infinite if there is none; then no pair of the main analysis is left either."""
    return extremes(data, Way())[0]


def extremes(data, way):
    """That and the highest NS, with the results that a way counts among them: a removed episode's own that is on file elsewhere where removed files are scored
    (7.1), and those that the way puts back in (10.4)."""
    low, high = {}, {}
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = data.oracle - data.naive
        for arm, p in data.profit.items():
            ns, there = (p - data.naive[..., None]) / gap[..., None], ~np.isnan(p) & (gap > 0)[..., None]
            low[arm], high[arm] = np.where(there, ns, np.inf).min((0, 2), initial=np.inf), np.where(there, ns, -np.inf).max((0, 2), initial=-np.inf)
            for (i, j, k), profit in data.known.get(arm, ()):
                if gap[i, j] > 0 and (way.files if data.removed[arm][i, j, k] else way.known):
                    x = (profit - data.naive[i, j]) / gap[i, j]
                    low[arm][j], high[arm][j] = min(low[arm][j], x), max(high[arm][j], x)
    return low, high


def filling(data, how, arm):
    """Which of an arm's missing episodes a rerun fills in: every one or, with `only`, those that this arm lost to its own errors."""
    if not how.fill:
        return np.zeros(data.profit[arm].shape, bool)
    return np.isnan(data.profit[arm]) if how.only is None else data.own[arm] & (how.only == arm)


def fills_both(data, how):
    """7.6: whether a rerun fills in an episode of each arm on the pairs it takes. Then their losses can cancel in a slope; one arm's cannot."""
    return all(filling(data, how, arm)[defined(data, how)].any() for arm in data.profit)


@dataclass
class Scored:
    own: np.ndarray            # the differences, pairs by levels, each level on its own scale
    nominal: np.ndarray | None  # the same on 8.4's second scale; None for a profit scale
    ok: np.ndarray             # which of the pairs they are


def scored(data, how=MAIN, own=(), files=(), known=False):
    """The paired differences of one way of scoring. own: the arms whose own errors are scored at their lowest result (7.1's
    condition), whatever the rerun does with them; files and known: as in Way. An episode that is filled in has the profit that its NS stands for on its pair,
    and is then scored like every other (7.6)."""
    ok, gap, low, profits, there = defined(data, how), data.oracle - data.naive, lowest(data), {}, {}
    least, most = extremes(data, Way(own, files, known)) if files or known else (low, None)
    with np.errstate(invalid="ignore", divide="ignore"):
        for arm, profit in data.profit.items():
            condition = data.own[arm] & (arm in own)
            put = condition | filling(data, how, arm)
            ns = np.where(condition, least[arm][:, None], np.where(how.fill == "lowest", low[arm][:, None], 0.0))
            for _, j, which in (x for x in files if x[0] == arm):
                gone = data.removed[arm][:, j]
                put[:, j] |= gone
                ns[:, j] = np.where(gone, (least if which == LOW else most)[arm][j], ns[:, j])
            profits[arm] = np.where(put, data.naive[..., None] + ns * gap[..., None], profit)
            for at, value in data.known.get(arm, ()) if known else ():
                if not data.removed[arm][at]:
                    profits[arm][at], put[at] = value, True
            there[arm] = ~np.isnan(profit) | put
            ok = ok & (there[arm].all(2) if how.ten and profit.shape[2] > 1 else there[arm].any(2)).all(1)
        naive, top = data.naive.copy(), (data.hindsight if how.scale == "NS_h" else data.oracle).copy()
        if how.scale == "world":  # W15: averaged over that world's pairs in the analysis
            worlds = np.array([w for w, _ in data.pairs])
            for w in {w for w, used in zip(worlds, ok, strict=True) if used}:
                naive[worlds == w], top[worlds == w] = naive[ok & (worlds == w)].mean(0), top[ok & (worlds == w)].mean(0)
        over, means, size = top - naive, {}, 0.0
        for arm, profit in profits.items():
            score = profit if how.scale == "raw" else profit / data.oracle[:, :1, None] if how.scale == "share" else (
                (profit - naive[..., None]) / over[..., None])
            score, seeds = np.where(there[arm], score, 0.0), there[arm].sum(2)
            means[arm], size = score.sum(2) / seeds, size + np.abs(score).sum(2) / seeds
        d = settled(means[data.a] - means[data.b], size)[ok]
        return Scored(d, None if how.profit else d * (over / over[:, :1])[ok], ok)


def again(data, how):
    """7.1's condition: for each arm with own errors on the pairs that this second test takes, its differences with them at its lowest
    result, and how many they are. Where the rerun itself puts them there the second test is the first, and is left out."""
    out = {}
    for arm in data.profit:
        if not how.beside and data.own[arm].any() and not (how.fill == "lowest" and how.only in (None, arm)):
            s = scored(data, how, (arm,))
            if n := int(data.own[arm][s.ok].sum()):
                out[arm] = s, n
    return out


def further(data, how, favours=None):
    """7.1 and 10.4: what a test has to reject with too where the file of an episode was removed or a missing one's result is still on file, {Way: the
    differences}. The ways with an arm's own errors alone are again()'s. A removed file is scored at the lowest NS of its arm if the test favours that arm, else
    at the highest. favours: None for a slope, which counts as favouring each arm in turn and has to hold with either score at every level by itself. A pair
    goes back in only if both arms have a score there. A way that gives the same differences as another is no further test."""
    gone = [(arm, int(j)) for arm in data.profit for j in np.flatnonzero(data.removed[arm].any((0, 2)))]
    known = any(not data.removed[arm][at] for arm, found in data.known.items() for at, _ in found)
    if how.beside or not gone and not known:
        return {}
    files = [(), *(tuple((*x, which) for x, which in zip(gone, scores, strict=True)) for scores in product(
        *([LOW if arm == favours else HIGH] if favours else [LOW, HIGH] for arm, _ in gone)))] if gone else [()]
    owns = [(), *((arm,) for arm in data.profit if favours in (None, arm) and data.own[arm].any())]
    out, seen = {}, [scored(data, how), *(s for arm, (s, _) in again(data, how).items() if favours in (None, arm))]
    for back, scores, own in product((False, True)[:1 + known], files, owns):
        if back or scores:
            s = scored(data, how, own, scores, back)
            if not any(np.array_equal(s.ok, x.ok) and np.array_equal(s.own, x.own) for x in seen):
                seen.append(s)
                out[Way(own, scores, back)] = s
    return out


@dataclass(frozen=True)
class Test:
    """One one-sided test of 7.2, under 7.1's condition for an arm's own errors: it has to reject with them at the arm's lowest result too.
    A test at one level favours one arm. A slope counts as favouring each of the two, in turn."""
    p: float
    alpha: float
    own: dict             # arm: the p-value of the second test, for each arm that it favours and that has own errors
    lost: dict            # arm: how many they are
    barred: bool = False  # a slope that the main analysis lost by the condition, in a rerun that fills in both arms' episodes (7.6)
    more: dict = field(default_factory=dict)  # Way: the p-value of each further test that a removed file or a result on file asks for (7.1, 10.4)
    others: tuple = ()    # whether the same test rejects under each closing note that counts (10.3)

    first = property(lambda s: s.p <= s.alpha)
    fails = property(lambda s: tuple(arm for arm, p in s.own.items() if p > s.alpha))
    missed = property(lambda s: tuple(way for way, p in s.more.items() if p > s.alpha))
    rejects = property(lambda s: s.first and not s.fails and not s.barred and not s.missed and all(s.others))
    withdrawn = property(lambda s: s.first and bool(s.fails or s.missed))


def tests_made(results):
    """7.5's count, over comparisons and curves: every p-value of the main analysis that is set against an alpha, under each closing note that counts."""
    return sum(1 + len(t.own) + len(t.more) for r in results for x in states(r) if x.main.n for t in x.main.tests)


# ----------------------------------------------------------------------------- 10.3: more than one closing note
def states(x):
    """A comparison or curve under each combination of closing notes that counts, that of the last notes at the end."""
    return list(x.under.values()) or [x]


def together(outcomes):
    """10.3: the first of these outcomes, that of the last notes, with a yes only where every one of them has it. The figures stay its own. Condition 1's
    estimates are those of all."""
    o = outcomes[0]
    if not o.n:
        return o

    def agreed(which):
        tests = [which(x) if x.n else None for x in outcomes]
        return tests[0] and replace(tests[0], others=tuple(t is not None and t.rejects for t in tests))
    if isinstance(o, Outcome):
        return replace(o, size=sum((x.size for x in outcomes), ()),
                       **{side: agreed(lambda x, side=side: getattr(x, side)) for side in ("up", "down", "below", "above")})
    return replace(o, nominal=together([x.nominal for x in outcomes]), above=agreed(lambda x: x.above), below=agreed(lambda x: x.below),
                   **{name: tuple(agreed(lambda x, name=name, k=k: getattr(x, name)[k]) for k in range(len(getattr(o, name)))) for name in ("falls", "rises", "under")})


def under_each(last, under, by=()):
    """10.3: the comparison or curve of the last closing notes, held to every combination of notes that counts. under: {how a sentence names the combination: the
    same comparison there}, the last notes at the end; by: the decisions on the corrections. The second seed and the reruns are joined in the same way."""
    found = [last, *(x for x in under.values() if x is not last)]
    main = together([x.main for x in found])
    reruns = {h.name: together([x.reruns.get(h.name, x.main) for x in found]) for h in RERUNS if any(h.name in x.reruns for x in found)}

    def gives(o):
        return any(t.rejects and not m.rejects for t, m in zip(o.tests, main.tests, strict=False)) or getattr(o, "supported", False) and not main.supported
    return replace(last, main=main, second=together([x.second or x.main for x in found]) if any(x.second for x in found) else None,
                   reruns={name: o for name, o in reruns.items() if name in last.reruns or not gives(o)}, under=under, by=tuple(by),
                   **({"nominal": under_each(last.nominal, {k: x.nominal for k, x in under.items()}, by)} if isinstance(last, Curve) else {}))


EARLY, LATER, TOO_EARLY = "with the early runs", "with the later runs", "the runs that had started before the repair was reviewed"


def noted(x, abstract=False):
    """10.3's sentence, if the result is not the same under every closing note that counts. Two notes are what the protocol has words for; more go on in the same
    form. 8.5's category and its tests at the outermost level stay in the results."""
    found = {label: s.classes(s.main) for label, s in x.under.items()}
    parts = [what for what in dict.fromkeys(w for r in found.values() for w in r) if not (abstract and what in ("category", "last"))
             and (len({r.get(what) for r in found.values()}) > 1)]
    if not parts:
        return []
    says = {label: join(r[what] for what in r if what in parts or what in ("lead", "none")) for label, r in found.items()}
    if says.keys() == {EARLY, LATER}:
        return [WORDS["early"].format(decisions=join(x.by), early=says[EARLY], later=says[LATER])]
    first, *more = says
    said = [f"{first[0].upper()}{first[1:]} the result is {says[first]}",
            *(f"{label.replace('the closing notes', 'those').replace('the closing note', 'that')} it is {says[label]}" for label in more)]
    return [WORDS["corrected"].format(decisions=join(x.by), outcomes=", ".join([*said[:-1], f"and {said[-1]}"]))]


def dated(events):
    """{number of a closing note: how a sentence names it}: by its day, and by the time too if another has the same day."""
    days = Counter(e["ts"][:10] for e in events)
    return {e["seq"]: e["ts"][:10] + (f" {e['ts'][11:16]} UTC" if days[e["ts"][:10]] > 1 else "") for e in events}


def named_notes(notes):
    """How a sentence names one closing note of each block. notes: [(block, its date, whether its entries alone count)]."""
    out = []
    for alone in (True, False):
        at = [date + (f" (block {b})" if len(notes) > 1 else "") for b, date, only in notes if only is alone]
        if at:
            out.append(f"{'with the entries of' if alone else 'under'} the closing note{'s' if len(at) > 1 else ''} of {join(at)}")
    return join(out)


# ----------------------------------------------------------------------------- 7.5 and 7.6: one comparison
@dataclass
class Outcome:
    n: int
    estimate: float | None = None
    size: tuple = ()              # the estimate as it is, with the first arm's own errors scored, and in each further test that it is ahead (H4's condition 1)
    ends: tuple | None = None
    own_estimates: dict = field(default_factory=dict)  # arm: the estimate with its own errors at its lowest result
    own_ends: dict = field(default_factory=dict)       # arm: the interval of that
    tries: dict = field(default_factory=dict)          # Way: (pairs, estimate, interval or None) of the further tests
    up: Test | None = None        # a is ahead
    down: Test | None = None      # b is ahead
    below: Test | None = None     # 7.6: the difference is below delta, which favours b
    above: Test | None = None     # and above minus delta, which favours a
    drawn: bool = False           # some test used drawn sign vectors, so there is a second seed
    able: bool = False            # its tests could have rejected with these pairs (event 2917)
    gone: str = ""                # why a rerun with the hindsight bound is not made (E26)

    tests = property(lambda s: [t for t in (s.up, s.down, s.below, s.above) if t])

    @property
    def lead(self):
        return "none" if not self.n else "ahead" if self.up.rejects else "behind" if self.down.rejects else "neither"

    @property
    def equivalent(self):
        return None if self.below is None else self.below.rejects and self.above.rejects


def outcome(data, alpha, how=MAIN, seed=SEED):
    main = scored(data, how).own[:, 0]
    if not len(main):
        return Outcome(0, gone=taken_away(data, how))
    more, ways = again(data, how), {arm: further(data, how, arm) for arm in (data.a, data.b)}
    values = {None: main, **{arm: s.own[:, 0] for arm, (s, _) in more.items()}, **{way: s.own[:, 0] for found in ways.values() for way, s in found.items()}}
    both = lru_cache(None)(lambda arm, null: p_values(values[arm], null, seed, how.stat))

    def test(side, null, favours):
        """side: 0 above null, 1 below it."""
        own = {favours: both(favours, null)[side]} if favours in more else {}
        return Test(both(None, null)[side], alpha, own, {arm: more[arm][1] for arm in own}, more={way: both(way, null)[side] for way in ways[favours]})

    estimate, own = float(over_pairs(main, how.stat)), {arm: float(over_pairs(values[arm], how.stat)) for arm in more}
    tries = {way: (len(values[way]), float(over_pairs(values[way], how.stat)), ends(values[way], alpha, seed) if how.stat == "mean" else None)
             for found in ways.values() for way in found}
    o = Outcome(len(main), estimate, (estimate, own.get(data.a, estimate), *(tries[way][1] for way in ways[data.a])), own_estimates=own, tries=tries,
                up=test(0, 0.0, data.a), down=test(1, 0.0, data.b),
                able=could_reject(len(main), alpha, how.stat), drawn=max(map(len, values.values())) > EXACT)
    if not how.profit:
        o.below, o.above = test(1, DELTA, data.b), test(0, -DELTA, data.a)
    if how.stat == "mean":  # W7: with the interquartile mean there are p-values and no interval
        o.ends, o.own_ends = ends(main, alpha, seed), {arm: ends(values[arm], alpha, seed) for arm in more}
    return o


def taken_away(data, how):
    return data.no_bound if how.scale == "NS_h" else ""


def mark(o):
    """What the results table says of tests that say nothing: 7.6 for a rerun (event 2917), W11 for the main analysis, E26 for the bound."""
    return o.gone or "no pair left" if not o.n else "" if o.able else "could not have rejected"


@dataclass(frozen=True)
class Unchecked:
    """What stands for a yes of the main analysis that a rerun could not have given with its pairs (event 2917)."""
    how: How
    n: int
    against: str = ""  # the comparison
    value: str = ""    # the rerun's estimate, printed
    of: str = ""       # which estimate of a curve
    beyond: str = ""   # the value tested, if the estimate lies on its other side
    gone: str = ""     # why the rerun is not made (E26)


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
        out.append(WORDS["unable"].format(reruns=join(reruns), pairs=n_pairs(n), estimates=said))
    for how in dict.fromkeys(i.how for i in items if not i.n):
        found = [i for i in items if i.how == how and not i.n]
        if found[0].gone:  # D9: 7.6 has no words for a rerun that a decision takes away
            out.append(f"This could not be checked with {how.alone}, which is {found[0].gone}.")
            continue
        whose = [i.of for i in found] if all(i.of for i in found) else [i.against for i in found] if len(found) < among else []
        out.append(WORDS["no pair for it"].format(rerun=" ".join([how.alone, *([join(whose)] if whose else [])])))
    return out


@dataclass(frozen=True)
class Change:
    """A rerun that gives another classification than the main analysis (7.6)."""
    how: How
    results: str        # what it gives, for the results
    abstract: str = ""  # the same without a yes that stays in the results; empty if nothing else changes there
    fallen: tuple = ()  # the yeses of the main analysis that it takes away and that the abstract can state
    held: bool = False  # by filling in it gives a yes that stays in the results
    filled: tuple = ()  # the episodes that it fills in, as (cause, how many), if by that it gives a yes
    pairs: tuple = ()   # its number of pairs and the main analysis's, if its own denominator leaves some out (S5)


def lost_by(data, way, arm):
    """10.4's words for the episodes of one arm that go into a further test together: "`<n>` episodes of ppo whose files had been removed or changed (`<decision>`)"."""
    ok = scored(data, MAIN, *way).ok
    gone, own = data.removed[arm][ok] & any(x[0] == arm for x in way.files), data.own[arm][ok] & (arm in way.own)
    n, by = int(gone.sum()), ", ".join(sorted({*data.decided[arm][ok][gone]})) if gone.any() else ""
    return f"{episodes(n)} of {arm} whose files had been removed or changed ({by})" + (f" and the {int(own.sum())} that it lost to its own errors" if own.any() else "")


def fewer_pairs(how, o, main):
    return (o.n, main.n) if how.scale in ("NS_h", "share") and o.n < main.n else ()


def depends(changes, abstract=False):
    """7.6's sentence on the reruns that change a classification. In the abstract, one that takes a yes away and gives another that stays in the
    results is named in the short form, and one that only gives such a yes is not named. The results add what was filled in, and both add the
    pairs that another denominator left out."""
    short = [c for c in changes if abstract and c.held and c.fallen]
    full = [c for c in changes if c not in short and (c.abstract or not abstract)]
    results, counts, out = {}, {}, []
    for c in full:
        results.setdefault(c.abstract if abstract else c.results, []).append(c.how.words)
        if c.filled and not abstract:
            counts.setdefault(c.filled, []).append(c.how.words)
    if full:
        out.append(WORDS["depends"].format(what=join(dict.fromkeys(c.how.group for c in full)), results="; ".join(
            f"with {join(words)}, the result is {result}" for result, words in results.items())))
    for filled, words in counts.items():
        out[-1] += f" Episodes filled in{'' if len(counts) == 1 else ' with ' + join(words)}: {sum(n for _, n in filled)} (" + ", ".join(
            f"{cause} {n}" for cause, n in filled) + ")."
    for how, (n, main) in ((c.how, c.pairs) for c in full if c.pairs):
        out[-1] += " " + WORDS["fewer pairs"].format(rerun=how.words, were="was" if n == 1 else "were", pairs=n_pairs(n), main=main)
    for fallen, filled in dict.fromkeys((c.fallen, c.filled) for c in short):
        reruns = [c.how.words for c in short if (c.fallen, c.filled) == (fallen, filled)]
        out.append(WORDS["depends, short"].format(
            rerun=join(reruns), fills="fills" if len(reruns) == 1 else "each fill", episodes=episodes(sum(n for _, n in filled)), yes=join(fallen),
            are="is" if len(fallen) == 1 else "are", those="that rerun gives" if len(reruns) == 1 else "those reruns give"))
    return out


def filled_in(data, how, leaving=()):
    """How many episodes a rerun fills in on the pairs it takes, those of `leaving` apart, by cause."""
    ok = scored(data, how).ok & np.array([p not in leaving for p in data.pairs])
    return Counter(str(c) for arm, cause in data.cause.items() for c in cause[ok][filling(data, how, arm)[ok]])


@dataclass
class Study:
    """A comparison of 7.5 with its second seed and its reruns."""
    data: Data
    alpha: float
    main: Outcome
    second: Outcome | None
    reruns: dict
    under: dict = field(default_factory=dict)  # 10.3: the same under each closing note that counts, if there is more than one (under_each)
    by: tuple = ()                             # and the decisions on the corrections

    def name(self, arm):
        return self.data.names.get(arm) or NAMES.get(arm, arm)

    def classes(self, o):
        """What 10.3's sentence compares between closing notes: who is ahead, and practical equivalence."""
        return {"lead": self.says(MAIN, o, equal=False), "equivalence": f"{'' if o.equivalent else 'not '}practically equivalent"} if o.n else {"none": "no pair left"}

    @cached_property
    def changes(self):
        """The reruns that give another classification (W9), on a profit scale by who is ahead alone. A rerun that could not have
        rejected shows no dependence, and is left to unchecked()."""
        m, (a, b), out = self.main, (self.name(self.data.a), self.name(self.data.b)), []
        leads = {"ahead": f"the lead of {a} over {b}", "behind": f"the lead of {b} over {a}"}
        for h, o in compared(self.reruns):
            if not o.able or not self.differs(o, h.profit):
                continue
            moved, equal = o.lead != m.lead, not h.profit and o.equivalent != m.equivalent
            fallen = [leads[m.lead]] if moved and m.lead in leads else []
            fallen += ["practical equivalence"] if equal and m.equivalent else []
            lead = bool(h.fill) and moved and o.lead in leads and not self.reached(h, o.lead)  # a lead that stays in the results
            alike = bool(h.fill) and equal and o.equivalent  # practical equivalence by filling in always does
            said = "" if lead or alike and not moved else self.says(h, o, equal=not alike)
            gives = h.fill and (moved and o.lead in leads or equal and o.equivalent)
            out.append(Change(h, self.says(h, o), said, tuple(fallen), lead or alike, tuple(sorted(filled_in(self.data, h).items())) if gives else (),
                              fewer_pairs(h, o, m)))
        return out

    def reached(self, how, lead):
        """7.6: whether the rerun gives this lead too when it fills in only what the arm spoken against lost to its own errors."""
        against = self.data.b if lead == "ahead" else self.data.a
        return all(outcome(x.data, x.alpha, replace(how, only=against)).lead == lead for x in states(self))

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
                                     beyond=other_side(x, claims) if o.n else "", gone=o.gone))
        return out

    def differs(self, o, by_lead=False):
        return o.lead != self.main.lead or not by_lead and o.equivalent != self.main.equivalent

    def says(self, how, o, equal=True):
        """A classification in words. equal: whether a change in practical equivalence is said too."""
        a, b = self.name(self.data.a), self.name(self.data.b)
        lead = {"ahead": f"{a} ahead of {b}", "behind": f"{b} ahead of {a}", "neither": f"{a} not distinguished from {b}"}[o.lead]
        same = not equal or how.profit or o.equivalent == self.main.equivalent
        return lead + ("" if same else ", and practically equivalent" if o.equivalent else ", and not practically equivalent")

    def flags(self, abstract=False):
        """10.3's sentence on the closing notes, then W9's: the second seed, and one for all reruns."""
        unstable = self.second is not None and self.differs(self.second)
        return noted(self, abstract) + ([WORDS["unstable"].format(other=self.says(MAIN, self.second))] if unstable else []) + depends(self.changes, abstract)

    def equivalence(self):
        """7.6's sentence on practical equivalence with 5.4's beside it or, if an arm's own errors take it back, 7.1's in its place."""
        m, other = self.main, self.name(self.data.b)
        if m.equivalent:
            return [WORDS["equivalent"].format(arm=other, delta=DELTA), WORDS["smaller"]]
        if not (m.below and m.below.first and m.above.first):
            return []
        lost, out = m.above.lost | m.below.lost, []
        if arms := [arm for t in (m.above, m.below) for arm in t.fails]:
            n = sum(lost[arm] for arm in arms)
            out.append(WORDS["not equivalent"].format(other=other, delta=DELTA, episodes=episodes(n), arms=join(trained(arm, self.name) for arm in arms),
                                                      their="its" if len(arms) == 1 else "their", were="was" if n == 1 else "were"))
        if ways := [w for t in (m.above, m.below) if (w := blamed(t))]:
            parts = dict.fromkeys(x for w in ways for x in put_back(self.data, w, self.name, f"its {LOW} and at its {HIGH} result"))
            out.append(WORDS["not equivalent, files"].format(other=other, delta=DELTA, once=join(parts)))
        return out

    def taken_back(self):
        """7.1's sentences for a lead that the arm's own errors take back, and for one that an episode with a removed file does."""
        m, (a, b), out = self.main, (self.data.a, self.data.b), []
        for t, front, behind in ((m.up, a, b), (m.down, b, a)):
            if t and t.withdrawn:
                out += [taken_back(arm, t.lost[arm], self.name, f"{num(m.own_estimates[arm])}, {level(self.alpha)} interval {span(m.own_ends[arm])}") for arm in t.fails]
                if way := blamed(t):
                    _, estimate, found = m.tries[way]
                    out.append(WORDS["taken back, files"].format(a=self.name(front), b=self.name(behind), once=join(put_back(self.data, way, self.name)),
                                                                 figures=f"{num(estimate)}, {level(self.alpha)} interval {span(found)}"))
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
        return {"T_k": over_pairs(by_seed(ns[:, 0], other[:, 0])), "IQM of NS": seeds_iqm(ns[:, 0])}

    def seed_pairs(self):
        """7.2: how many pairs each T_k rests on."""
        return {"T_k": np.count_nonzero(~np.isnan(per_seed(self.data)[0][:, 0]), 0).tolist()}


def per_seed(data):
    """The NS of the two arms on the pairs of the main analysis (pairs, levels, training seeds), and the pairs' gaps."""
    ok = scored(data).ok
    low, gap = data.naive[ok][..., None], (data.oracle - data.naive)[ok][..., None]
    return (data.profit[data.a][ok] - low) / gap, (data.profit[data.b][ok] - low) / gap, gap[..., 0]


def missing_otherwise(data):
    """7.1: on how many of the planned pairs a training seed of ppo is missing, at any level, for another reason than its own errors."""
    return int((np.isnan(data.profit["ppo"]) & ~data.own["ppo"]).any((1, 2)).sum())


def seeds_iqm(ns):
    return np.array([trim_mean(v[~np.isnan(v)], 0.25) for v in ns.T])


def compare(data, alpha):
    main = outcome(data, alpha)
    second = outcome(data, alpha, seed=SECOND) if main.drawn else None
    return Study(data, alpha, main, second, {h.name: outcome(data, alpha, h) for h in RERUNS if (main.n or h.beside) and applies(h, data)})


def left_out(data, how=MAIN):
    """The pairs that are out, each level and reason (5.4, 7.1, 8.4). For a rerun, those that its own denominator takes out of the
    main analysis (S5)."""
    if how is not MAIN and taken_away(data, how):
        return []
    if how is not MAIN:
        gone = defined(data) & ~defined(data, how)
        bad = {f"J_{data.top} is 0 or less": data.oracle[:, :1] <= 0} if how.scale == "share" else {
            "no episode of hindsight": np.isnan(data.hindsight), "D_h is 0 or less": data.hindsight - data.naive <= 0}
        return [{"pair": data.pairs[i], "level": int(j), "reason": reason} for reason, at in bad.items() for i, j in np.argwhere(at) if gone[i]]
    out, ok = [], scored(data).ok
    for i, j in np.argwhere(~ok[:, None] & np.ones_like(data.naive, bool)):
        lacks = [name for name, v in (("naive", data.naive), (data.top, data.oracle)) if np.isnan(v[i, j])]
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


def n_pairs(n):
    return "one pair" if n == 1 else f"{n} pairs"


def trained(arm, name):
    return "the trained policy" if arm == "ppo" else name(arm)


def scored_low(arm, n, name):
    """What 7.1's sentences for an arm's own errors say of the episodes."""
    return WORDS["scored low"].format(episodes=episodes(n), arm=trained(arm, name), were="was" if n == 1 else "were")


def put_back(data, way, name, at=""):
    """The same for each group of episodes that a further test puts back in: those whose file somebody removed, each arm with its scores, then those lost to an
    arm's own errors. at: the words for the scores, where both are meant."""
    ok, out, last = scored(data, MAIN, *way).ok, [], len(data.x) - 1
    for arm in dict.fromkeys(arm for arm, *_ in way.files):
        gone, by = data.removed[arm][ok], {}
        for _, j, which in (x for x in way.files if x[0] == arm):
            by.setdefault(which, []).append("without shift" if j == 0 else "at the outermost level" if j == last else f"at level {j}")
        scores = f"its {next(iter(by))} result" if len(by) == 1 else join(f"its {which} result {join(where)}" for which, where in by.items())
        n = int(gone.sum())
        out.append(WORDS["scored, files"].format(episodes=episodes(n), arm=trained(arm, name), decision=", ".join(sorted({*data.decided[arm][ok][gone]})),
                                                 were="was" if n == 1 else "were", scores=at or scores))
    return out + [scored_low(arm, n, name) for arm in way.own if (n := int(data.own[arm][ok].sum()))]


def blamed(test):
    """The further test that a sentence names, the one with the fewest groups: the removed files alone or, unless the arm's own errors take the claim back by
    themselves and have their sentence, both. None too if only a result still on file does it: the protocol has no sentence for that (U6, U7)."""
    missed = [way for way in test.missed if way.files and not way.known]
    return next((way for way in missed if not way.own), None if test.fails or not missed else missed[0])


def taken_back(arm, n, name, figures):
    return WORDS["taken back"].format(arm=trained(arm, name), once=scored_low(arm, n, name), figures=figures)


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
    own_estimates: dict = field(default_factory=dict)  # arm: the two slopes and the two outermost differences with its own errors scored
    own_ends: dict = field(default_factory=dict)       # arm: their intervals
    tries: dict = field(default_factory=dict)          # Way: (pairs, the same four estimates, their intervals) of the further tests
    falls: tuple = ()             # a test for each scale
    rises: tuple = ()
    under: tuple = ()             # condition 3: below delta at the outermost level
    above: Test | None = None     # 8.5's two tests at the outermost level, on the level's own scale
    below: Test | None = None
    nominal: Outcome | None = None  # C2.1 (or C2.2), scored in the same way
    drawn: bool = False
    able: bool = False            # the curve's own tests could have rejected with these pairs (event 2917)
    gone: str = ""                # as in Outcome

    tests = property(lambda s: [t for t in (*s.falls, *s.rises, *s.under, s.above, s.below) if t])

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
    category0 = property(lambda s: categorise(s.level0, s.x, s.nominal.lead == "ahead", s.last == "above")[0])  # against the gap without shift
    crossings = property(lambda s: s.kind[1])


def slopes(d, x):
    """Each pair's least-squares slope on the shift size (8.4)."""
    w = x - x.mean()
    w /= w @ w
    return settled(d @ w, np.abs(d) @ np.abs(w))


def curve_outcome(data, nominal, how=MAIN, seed=SEED, barred=()):
    """barred: the slope tests, as ("falls", scale), that the main analysis lost by 7.1's condition. A rerun that fills in both arms'
    episodes does not give them back (7.6)."""
    main, alpha = scored(data, how), ALPHA["H4"]
    if not len(main.own):
        return CurveOutcome(0, nominal=nominal, gone=taken_away(data, how))
    more, scales = again(data, how), ("own",) if how.profit else ("own", "nominal")
    ways = {favours: further(data, how, favours) for favours in (None, data.a, data.b)}
    of = {None: main, **{arm: s for arm, (s, _) in more.items()}, **{way: s for found in ways.values() for way, s in found.items()}}

    def slope(scale):
        return lambda s: slopes(getattr(s, scale), data.x)

    def last(scale):
        return lambda s: getattr(s, scale)[:, -1]

    def test(value, side, null, *favours):
        ps = {arm: p_values(value(of[arm]), null, seed, how.stat)[side] for arm in (None, *(arm for arm in favours if arm in more))}
        back = {way: p_values(value(of[way]), null, seed, how.stat)[side] for way in ways[favours[0] if len(favours) == 1 else None]}
        return Test(ps.pop(None), alpha, ps, {arm: more[arm][1] for arm in ps}, more=back)

    def sloping(name, side):  # a slope moves with what was lost at either end, so it counts as favouring each arm in turn (event 2963)
        return tuple(replace(test(slope(s), side, 0.0, data.a, data.b), barred=(name, k) in barred) for k, s in enumerate(scales))

    k = len(scales)
    values = [slope(s) for s in scales] + ([] if how.profit else [last(s) for s in scales])  # delta and zero at the outermost level
    estimates = {arm: tuple(float(over_pairs(v(s), how.stat)) for v in values) for arm, s in of.items()}
    o = CurveOutcome(len(main.own), data.x, over_pairs(main.own, how.stat), None if how.profit else over_pairs(main.nominal, how.stat), nominal=nominal,
                     slope=estimates[None][:k], outer=estimates[None][k:], own_estimates={arm: estimates[arm] for arm in more},
                     able=could_reject(len(main.own), alpha, how.stat), falls=sloping("falls", 1), rises=sloping("rises", 0),
                     drawn=max(len(s.own) for s in of.values()) > EXACT)
    if how.stat == "mean":
        found = {arm: tuple(ends(v(s), alpha, seed) for v in values) for arm, s in of.items()}
        o.ends, o.outer_ends, o.own_ends = found[None][:k], found[None][k:], {arm: found[arm] for arm in more}
    o.tries = {way: (len(of[way].own), estimates[way], found[way] if how.stat == "mean" else None) for w in ways.values() for way in w}
    if not how.profit:
        o.under = tuple(test(last(s), 1, DELTA, data.b) for s in scales)
        o.above, o.below = test(last("own"), 0, 0.0, data.a), test(last("own"), 1, 0.0, data.b)
    return o


MOVED = {"declined": "a decline", "rose": "a rise", "none": "no change", "neither": "neither a decline nor a rise"}
LAST = {k: f"{who} at the outermost level" for k, who in (("above", "the trained policy ahead"), ("below", "the tuned heuristic ahead"), (None, "neither arm ahead"))}
YES = {"declined": "the decline", "rose": "the rise"}
VERBS = {"declined": "declined", "rose": "rose", "none": "did not change by an amount the design could establish"}
AGAINST = ("against each level's own reference gap", "against the gap without shift")
SAME_PAIRS = ("against each level's own reference gap", "against the same pairs' gap without shift")
SLOPES = tuple(f"for the slope {x}" for x in AGAINST)
OUTER = ("at the outermost level against its own reference gap", "at the outermost level against the gap without shift")


def moved(changes):
    """H4a's classification in words, with the scale and the direction where the two scales differ."""
    if len(set(changes)) == 1:
        return MOVED[changes[0]]
    return ("a change on one scale only, " if "none" in changes else "opposite changes on the two scales, ") + join(
        f"{MOVED[x]} {AGAINST[k]}" for k, x in enumerate(changes) if x != "none")


class Part(NamedTuple):
    """One part of a rerun's classification of a curve that differs from the main analysis."""
    what: str      # slope, H4b or last (8.5's tests at the outermost level, which never stand in the abstract)
    words: str
    gives: bool    # it is a yes that the main analysis does not give
    takes: tuple   # the yeses of the main analysis that it takes away, in 7.6's words


@dataclass
class Curve:
    """A family-direction: H4a, H4b and 8.5's category, with the second seed and the reruns."""
    data: Data
    family: str
    direction: str
    nominal: Study                # C2.1 or C2.2
    main: CurveOutcome
    second: CurveOutcome | None
    reruns: dict
    under: dict = field(default_factory=dict)  # as in Study
    by: tuple = ()

    key = property(lambda s: f"{s.family} {s.direction}")
    left_out = property(lambda s: left_out(s.data))
    fewer_seeds = property(lambda s: fewer_seeds(s.data))

    def name(self, arm):
        return self.data.names.get(arm) or NAMES.get(arm, arm)

    def classes(self, o):
        """What 10.3's sentence compares between closing notes: H4a, condition 1's size, H4b, 8.5's category and its tests at the outermost level."""
        if not o.n:
            return {"none": "no pair left"}
        return {"slope": moved(o.changes), "size": f"a nominal advantage {'of at least' if o.big else 'below'} {DELTA} by an estimate that counts",
                "H4b": f"H4b {'' if o.supported else 'not '}supported", "category": f"category {o.category} ({CATEGORIES[o.category]})", "last": LAST[o.last]}

    def changed(self, o):
        """The conditions of H4b that a rerun turns round, those left out that fail for want of pairs alone (event 2917)."""
        lost = self.main.supported
        return [i + 1 for i, (x, y) in enumerate(zip(o.conditions, self.main.conditions, strict=True)) if x != y and not (lost and o.out_of_reach[i])]

    def parts(self, how, o):
        """What of a rerun's classification differs (W9), and not for want of pairs alone (event 2917). On a profit scale only the slope
        is compared, with H4a's classification (S5)."""
        m, out = self.main, []
        if how.profit:
            was, now = (x if x in YES else "neither" for x in (m.joint, o.joint))
            return [Part("slope", MOVED[now], now in YES, (YES[was],) if was in YES else ())] if o.able and now != was else []
        if o.able and o.changes != m.changes:
            gone = [k for k, x in enumerate(m.changes) if x not in ("none", o.changes[k])]
            takes = (YES[m.joint],) if m.joint in YES else tuple(f"{YES[m.changes[k]]} {AGAINST[k]}" for k in gone)
            out.append(Part("slope", moved(o.changes), any(x not in ("none", m.changes[k]) for k, x in enumerate(o.changes)), takes))
        if o.supported != m.supported and self.changed(o):
            out.append(Part("H4b", f"H4b {'' if o.supported else 'not '}supported (section 1, condition {join(map(str, self.changed(o)))})",
                            o.supported, ("H4b",) if m.supported else ()))
        if o.able and o.last != m.last:
            out.append(Part("last", LAST[o.last], o.last is not None, ()))
        return out

    @cached_property
    def changes(self):
        out = []
        for h, o in compared(self.reruns):
            parts = self.parts(h, o)
            gives = bool(h.fill) and any(p.gives for p in parts)
            alone = [self.alone(h, arm) for arm in self.data.profit] if gives else []

            def held(p, h=h, o=o, alone=alone):
                """7.6: a yes that filling in gives, and that neither arm's own errors give by themselves, stays in the results."""
                return bool(h.fill) and p.gives and not any(x.supported if p.what == "H4b" else all(
                    y in ("none", z) for y, z in zip(o.changes, x.changes, strict=True)) for x in alone)
            if parts:
                shown = [p for p in parts if p.what != "last"]
                left = [p.words for p in shown if not held(p)]
                out.append(Change(h, join(p.words for p in parts), join(left) if left else "", tuple(y for p in shown for y in p.takes),
                                  any(held(p) for p in shown), self.filled(h, parts) if gives else (), fewer_pairs(h, o, self.main)))
        return out

    def alone(self, how, arm):
        """A rerun that fills in episodes, with those alone that one arm lost to its own errors."""
        how = replace(how, only=arm)
        return together([curve_outcome(x.data, outcome(x.nominal.data, x.nominal.alpha, how) if how.name in x.nominal.reruns else x.nominal.main, how)
                         for x in reversed(states(self))])

    def filled(self, how, parts):
        """The episodes that a rerun fills in, by cause. For H4b those of the nominal comparison count too, each once."""
        found = filled_in(self.data, how)
        if any(p.what == "H4b" for p in parts):
            found += filled_in(self.nominal.data, how, {p for p, used in zip(self.data.pairs, scored(self.data, how).ok, strict=True) if used})
        return tuple(sorted(found.items()))

    def unchecked(self, abstract=False):
        """The yeses of the main analysis that a rerun could not have given with its pairs (event 2917)."""
        m, out = self.main, []
        for h, o in compared(self.reruns):
            moves = m.changes if not h.profit else m.changes[:1] if m.joint in YES else ()
            h4b = not h.profit and m.supported and not o.supported and not self.changed(o)
            claims = [(0, {"above": 1, "below": -1}[m.last])] if m.last and not h.profit and not abstract else []
            if not o.n and (h4b or claims or set(moves) - {"none"}):
                out.append(Unchecked(h, 0, gone=o.gone))
            elif not o.able:
                out += [Unchecked(h, o.n, value=num(x, 4), of="for the slope" if h.profit else where, beyond=other_side(x, [(0, 1 if way == "rose" else -1)]))
                        for x, way, where in zip(o.slope, moves, SLOPES, strict=False) if way != "none"]
                for i, x in enumerate(o.outer):
                    if tested := (claims if i == 0 else []) + ([(DELTA, -1)] if h4b else []):
                        out.append(Unchecked(h, o.n, value=num(x), of=OUTER[i], beyond=other_side(x, tested)))
            if h4b and not o.conditions[0] and not o.gone:
                out.append(Unchecked(h, o.nominal.n, value=num(o.nominal.estimate) if o.nominal.n else "", of="without shift"))
        return out

    def flags(self, abstract=False):
        unstable = [p.words for p in (self.parts(MAIN, self.second) if self.second else []) if not (abstract and p.what == "last")]
        return noted(self, abstract) + ([WORDS["unstable"].format(other=join(unstable))] if unstable else []) + depends(self.changes, abstract)

    def seed_values(self):
        """7.2's ten values for H4's comparisons: each training seed's slope and difference at the outermost level, on the two scales,
        and its interquartile mean of NS there. A pair counts for the seeds whose episodes the value needs."""
        ns, other, gap = per_seed(self.data)
        own = np.moveaxis(by_seed(ns, other), 1, 2)  # pairs, training seeds, levels
        scales = {"own": own, "nominal": own * (gap / gap[:, :1])[:, None]}
        return {**{f"T_k slope_{k}": over_pairs(slopes(v, self.data.x)) for k, v in scales.items()},
                **{f"T_k outermost_{k}": over_pairs(v[..., -1]) for k, v in scales.items()}, "IQM of NS outermost": seeds_iqm(ns[:, -1])}

    def seed_pairs(self):
        """7.2: how many pairs each T_k rests on: for a slope those with the seed's episode at every level, else those with one at the outermost."""
        there = ~np.isnan(per_seed(self.data)[0])
        slope, last = np.count_nonzero(there.all(1), 0).tolist(), np.count_nonzero(there[:, -1], 0).tolist()
        return {f"T_k {what}_{k}": n for what, n in (("slope", slope), ("outermost", last)) for k in ("own", "nominal")}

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

    def taken_back(self, abstract=False):
        """7.1's sentences for what an arm's own errors or a removed file take back: a slope, for each direction and once for both scales if the same episodes
        do it there (event 2981); then the outermost level, one sentence for each arm. 8.5's two tests there never stand in the abstract."""
        m, out = self.main, []
        for change, tests in (("decline", m.falls), ("rise", m.rises)):
            by = {}
            for k, t in enumerate(tests):
                if t.first and (t.fails or blamed(t)):
                    by.setdefault((t.fails, blamed(t)), []).append(k)
            for (arms, way), scales in by.items():
                groups = [scored_low(arm, tests[scales[0]].lost[arm], self.name) for arm in arms] + ([join(put_back(self.data, way, self.name))] if way else [])
                once = ", nor, taken separately, once ".join(groups)
                out.append(WORDS["slope taken back"].format(change=change, family=FAMILIES[self.family], direction=self.direction, once=once,
                                                            scales=SAME_PAIRS[scales[0]] if len(scales) == 1 else "both " + " and ".join(SAME_PAIRS)))
        last = [*enumerate(m.under), *([] if abstract else [(0, m.above), (0, m.below)])]
        for arm in self.data.profit:
            found = {k: t for k, t in last if t.withdrawn and arm in t.fails}
            if found:
                figures = "; ".join(f"{num(m.own_estimates[arm][2 + k])} {OUTER[k]}, {level(ALPHA['H4'])} interval {span(m.own_ends[arm][2 + k])}"
                                    for k in sorted(found))
                out.append(taken_back(arm, next(iter(found.values())).lost[arm], self.name, figures))
        by = {}
        for (k, t), front in zip(last, (*[self.data.b] * len(m.under), self.data.a, self.data.b), strict=False):
            if t.first and (way := blamed(t)):
                by.setdefault((front, way), set()).add(k)
        for (front, way), scales in by.items():
            figures = "; ".join(f"{num(m.tries[way][1][2 + k])} {OUTER[k]}, {level(ALPHA['H4'])} interval {span(m.tries[way][2][2 + k])}" for k in sorted(scales))
            out.append(WORDS["taken back"].format(arm=trained(front, self.name), once=join(put_back(self.data, way, self.name)), figures=figures))
        return out

    def sentences(self, abstract=False):
        """8.6's sentences for this family-direction, in order. abstract: the wording for where the abstract has them. Against pto they are
        S4's (W16), which never stand there."""
        m, other = self.main, self.data.b
        words = {"family": FAMILIES[self.family], "direction": self.direction}
        if abstract and other != "heuristic":
            return []
        if not m.n:
            return [secondary(WORDS["no pair"].format(**words), other)]
        out = []
        if m.nominal.lead == "ahead" and min(m.nominal.size) < DELTA - TIE:
            as_is, scored_too, *_ = m.nominal.size
            if as_is < DELTA - TIE:
                out.append(WORDS["small"].format(delta=DELTA))
            elif scored_too < DELTA - TIE:
                out.append(WORDS["small with own errors"].format(estimate=num(as_is), delta=DELTA, second=num(scored_too), lost=(
                    f"{episodes(m.nominal.up.lost[self.data.a])} that it lost to its own errors")))
            elif way := next((w for w in m.nominal.up.more if w.files and not w.known and m.nominal.tries[w][1] < DELTA - TIE), None):
                out.append(WORDS["small with own errors"].format(estimate=num(as_is), delta=DELTA, second=num(m.nominal.tries[way][1]),
                                                                 lost=lost_by(self.nominal.data, way, self.data.a)))
        if not (abstract and m.category in ("R", "U")):  # 13.2: in the results, and not in the abstract
            boot = bootstrap(self.data) if m.category == "B" else None
            first, *more = category_sentences(m.level, m.x, self.family, self.direction, m.nominal.lead == "ahead", m.last, m.supported, boot=boot,
                                              voice=None, c21=self.nominal.figures() if self.nominal.main.n else "no pair left", outermost=not abstract)
            another = [] if abstract or m.category0 == m.category else [WORDS["other category"].format(name=f"{m.category0} ({CATEGORIES[m.category0]})")]
            out += [first, *filter(None, [boot and warning(self.data.pairs)]), *another, *more]
        out.append(self.change_sentence())
        if not m.able:
            out.append(WORDS["too few"].format(pairs=n_pairs(m.n)))
        if m.under[0].rejects != m.under[1].rejects:
            out.append(WORDS["one scale under"].format(delta=DELTA, scale=AGAINST[0 if m.under[0].rejects else 1].removeprefix("against ")))
        said = self.taken_back(abstract) + self.flags(abstract) + could_not_check(self.unchecked(abstract))
        return [secondary(s, other) for s in out + said]


def curve(data, nominal, family, direction):
    """nominal: the comparison of the same two arms without shift, C2.1 or C2.2."""
    def of(how, seed=SEED, barred=()):
        return curve_outcome(data, nominal.second or nominal.main if seed == SECOND else nominal.reruns.get(how.name, nominal.main), how, seed, barred)
    main = of(MAIN)
    gone = {(name, k) for name in ("falls", "rises") for k, t in enumerate(getattr(main, name)) if t.withdrawn}
    return Curve(data, family, direction, nominal, main, of(MAIN, SECOND) if main.n and (main.drawn or nominal.second) else None,
                 {h.name: of(h, barred=gone if fills_both(data, h) else ()) for h in RERUNS
                  if main.n and (applies(h, data) or h.name in nominal.reruns and not h.beside)})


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


@lru_cache(maxsize=4)
def draws(worlds, k):
    """7.3's resamples, the same for every arm: the places of the pairs that each one drew, seeds within each world, and how often it drew each of the k
    training seeds (training seeds by resamples). worlds: the world of each pair, a tuple."""
    rng, at = np.random.default_rng(SEED), np.array(worlds)
    drawn = [np.flatnonzero(at == w)[rng.integers(0, (at == w).sum(), size=(B, (at == w).sum()))] for w in sorted(set(worlds))]
    picks = rng.integers(0, k, size=(B, k)) if k > 1 else np.zeros((B, 1), int)
    return np.concatenate(drawn, 1), np.stack([(picks == i).sum(1) for i in range(k)]).astype(float)


def bootstrap(data):
    """7.3's and 8.5's bootstrap of the break-even: seeds within each world, then the training seeds, the same at every level."""
    ns, other, _ = per_seed(data)
    drawn, seeds = draws(tuple(w for (w, _), used in zip(data.pairs, scored(data).ok, strict=True) if used), ns.shape[2])
    counts, there = np.stack([(drawn == i).sum(1) for i in range(drawn.shape[1])], 1).astype(float), ~np.isnan(ns)

    def over_seeds(v):  # over the training seeds drawn, pairs by resamples; NaN where none of them has an episode
        return [(np.where(there[:, j], v[:, j], 0) @ seeds) / (there[:, j] @ seeds) for j in range(len(data.x))]

    def mean(v):  # over the pairs drawn, resamples by levels
        return np.stack([(np.nan_to_num(x) * weight).sum(0) for x in v], 1)[kept > 0] / kept[kept > 0][:, None]
    with np.errstate(invalid="ignore", divide="ignore"):  # 7.2's rule holds in each resample too: each pair first, then their mean
        d = [settled(x, size) for x, size in zip(over_seeds(ns - other), over_seeds(np.abs(ns) + np.abs(other)), strict=True)]
    weight = counts.T * ~np.any([np.isnan(x) for x in d], 0)  # 8.4's pair rule, in each resample
    kept = weight.sum(0)
    where = np.array([first_zero(points, data.x) for points in settled(mean(d), mean([np.abs(x) for x in d]))])
    lo, hi = quantiles(where)
    return {"lo": lo, "hi": hi, "beyond": float(np.isinf(where).mean())}


def warning(pairs, dev=False, many=False):
    """7.3's warning for a bootstrap interval on few seeds per world, by the seeds planned (T3.7d, D11), and what it leaves open on development worlds. many:
    the words for several intervals."""
    per_world = Counter(w for w, _ in pairs)
    n = min(per_world.values())
    words = {1: "With one seed per world these intervals carry no evaluation-seed variance.",
             2: "With two seeds per world these intervals are too narrow (roughly 83% coverage, an analytic approximation)."}.get(n, "" if n > 5 else (
                 f"With {n} evaluation seeds per world, the within-world variance is understated by a factor of about {1 - 1 / n:.2f}, "
                 f"so {'these intervals are' if many else 'this interval is'} too narrow."))
    on_dev = "They also condition on the {} development worlds and say" if many else "It also conditions on the {} development worlds and says"
    return " ".join(filter(None, (words, dev and f"{on_dev.format(len(per_world))} nothing about other stores.")))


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
LARGER = "A larger gap between the naive rule and the reference planner makes every difference in score smaller"
NEITHER = "Neither a stronger reference planner nor a weaker naive rule is conservative everywhere."
WORDS = {
    # 13.2, H2
    "H2 holds": "Under equal, logged tuning budgets, these trained policies closed more of " + GAP + " than both a tuned base-stock "
                "heuristic{markdowns} and a stochastic predict-then-optimise planner, " + STORE + " ({heuristic}; {pto}).",
    "H2 behind": "Under equal, logged tuning budgets, {arms} closed more of " + GAP + " than these trained policies, " + STORE + " ({figures})",
    "H2 split": ", while these policies closed more of the gap than {arm} ({figures})",
    "H2 behind one": " and these policies were not distinguished from {arm} ({figures})",
    "H2 unclear": "Under equal, logged tuning budgets, these trained policies were not distinguished from {arm}, " + STORE + " ({figures})",
    "H2 ahead of one": " and were ahead of {arm} ({figures})",
    "sensitivity": "Against {arm}, the design could not establish whether the difference lies within {delta}; it could detect differences "
                   "of about {mde}, and its equivalence test at {delta} had power of about {power}.",
    "no sensitivity": "Against {arm}, the design could not establish whether the difference lies within {delta}.",
    "too few": "With {pairs} left, this test could not have rejected, whatever the differences were.",
    "equivalent": "The difference from {arm} was established to be smaller than {delta}, the smallest difference of interest, in either "
                  "direction.",
    # 5.4 gives what these two say and where they stand, and no words: these are learning_curves.py's where they fit
    "smaller": LARGER + f", and so makes it easier to establish that a difference is smaller than {DELTA}. " + NEITHER,
    "of H4": LARGER + f". That makes it harder for the lead without shift to reach {DELTA}, and easier for the lead at the outermost level to fall below it. " + NEITHER,
    # 13.2, H1
    "H1 holds": "These policies also closed more of the gap than each prompted language model tested ({models}).",
    "H1 behind": "{model} ({date}) closed more of the gap than these policies ({figures}).",
    "H1 unclear": "Against {model}, the difference was not distinguished{clause}.",
    "detect": "the design could detect differences of about {mde} (7.8)",
    "on record": "(these policies minus the model {figures}); the detectable difference worked out before the test is on record in {decision} (7.8)",
    "fewer than six": "with {pairs} left, this test could not have rejected, whatever the differences were",
    "six": "with six pairs, the test could establish a lead only if all six differences went the same way (7.8)",
    "H1 none": "There is no result against {model}, because {reasons}.",
    # 9.6 and 13.2, after a raise of the cap that came with test results known
    "H1 unconfirmed": "There is no confirmatory result against {model}, because {reasons}.",
    "H1 untested": "There is no confirmatory result against {model}: by the plan's cost rule, six pairs no longer fitted into the budget as it stood before it was raised with "
                   "test results known, after what had been spent by then on the arms that this budget had kept ({decision}).",
    "H1 all pairs": "In a secondary comparison on the pairs that were played, {model} closed more of the gap than these policies ({figures}; secondary, unadjusted, one of {N} "
                    "secondary intervals).",  # N is T7.2's count: until then the letter stands there, as in describe.py
    "H1 kept": "{model} stayed in this comparison only because the budget was raised with test results known ({decision}). That can only make H1 harder to support. A finding "
               "that {model} is ahead of these policies was made possible by that decision, and should be read with that in mind.",
    # 7.6 (W9 and event 2917) and 7.1 (W20)
    "unstable": "This result is Monte Carlo-unstable: a second set of sign vectors gives {other}.",
    "depends": "This depends on {what}: {results}.",
    "unable": "This could not be checked with {reruns}: with {pairs}, that test could not have rejected, whatever the differences were. "
              "Its {estimates}.",
    "no pair for it": "This could not be checked with {rerun}: no pair was left for it.",
    "fewer pairs": "With {rerun} there {were} {pairs}, against {main} in the main analysis, so the pairs left out may be the reason.",
    "depends, short": "This depends on how missing episodes are scored: with {rerun}, which {fills} in {episodes}, {yes} {are} no longer established. "
                      "The results say what {those} instead.",
    "scored low": "the {episodes} that {arm} lost to its own errors {were} scored at its lowest result",
    "scored, files": "the {episodes} of {arm} whose files had been removed or changed ({decision}) {were} scored at {scores}",
    "taken back, files": "On the episodes completed, the test put {a} ahead of {b}. It no longer did once {once} ({figures}), so we do not make the claim.",
    "taken back": "On the episodes it completed, the test favoured {arm}. It no longer did once {once} ({figures}), so we do not make the claim.",
    "slope taken back": "On the episodes completed, the advantage was established to {change} as {family} moved {direction}, measured {scales}. This was "
                        "no longer established once {once}, so we do not make the claim.",
    "not equivalent": "On the episodes completed, the difference from {other} was smaller than {delta}. This was no longer established "
                      "once the {episodes} that {arms} lost to {their} own errors {were} scored at the lowest result, so we do not claim it.",
    "not equivalent, files": "On the episodes completed, the difference from {other} was smaller than {delta}. This was no longer established once {once}, so "
                             "we do not claim it.",
    # 10.3, for a block with more than one closing note
    "corrected": "The record of missing episodes was corrected after a score or a profit had been read ({decisions}). {outcomes}. We claim only what holds "
                 "under every note.",
    # 7.1, for runs that started before a repair was reviewed
    "early": "Some episodes were played again before the decision on the repair and its review were on file, and a score or a profit of theirs had been seen "
             "({decisions}). With those runs the result is {early}, and with the later ones it is {later}. We claim only what holds with both.",
    # 13.4 (7.1, 10.4)
    "no lead for the title": "With the {episodes}, {model} would be ahead of these policies, so the title claims no lead.",
    # 8.3 (D-0271) and 8.6
    "d_L up": "visible at day 0 to the heuristic and to the trained arm's order formula, which both count the stock on order; to the "
              "trained policies' network only through its consequences",
    "small": "The nominal advantage was itself below {delta}, the smallest difference of interest, so H4's question of when it "
             "disappears does not arise. The curves below are descriptive.",
    "small with own errors": "On the episodes it completed, the trained policy's nominal advantage was {estimate}, at least {delta}. With "
                             "the {lost} scored at its lowest result, it was {second}, below {delta}. We "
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
         "moved ahead from an estimated {s} (a point estimate, given without an interval), and was established ahead at the outermost level.",
    "R, no crossing": "Without shift, the trained policy was not established ahead of the tuned heuristic ({c21}). Under {family} moved "
                      "{direction} its estimated advantage was above zero at every level, so there is no crossing, and it was "
                      "established ahead at the outermost level.",
    "U": "Without shift, the trained policy was not established ahead of the tuned heuristic, and it was not established ahead at the "
         "outermost level of {family} moved {direction}. No break-even is defined.",
    "M": "The advantage changed sign more than once across {family} moved {direction} (at {s}; point estimates, given without intervals). We report the "
         "curve and give no single break-even.",
    "Z": "On all test pairs the trained policy was established ahead of the tuned heuristic without shift ({c21}), but on the pairs of this "
         "curve its advantage without shift was not above zero ({first}). No break-even is defined for {family} moved {direction}.",
    "other category": "Measured against the same pairs' gap without shift, this curve would be in the category {name}.",
    "H4b too": "The decline, and the advantage at the outermost level falling below {delta}, were both established, " + BOTH_GAPS + ".",
    "H4b on this curve": "On this curve's pairs the decline, and an advantage below {delta} at the outermost level, were both established, "
                         + BOTH_GAPS + ".",
    "last below": "At the outermost level the tuned heuristic was established ahead.",
    "last not below": "At the outermost level the tuned heuristic was not established ahead.",
    "last above": "At the outermost level the trained policy was established ahead.",
    "last not above": "At the outermost level the trained policy was not established ahead, so that its advantage remained there is an estimate and not "
                      "an established result.",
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
    "not run": "Not run, of the nine planned: {cut}.",
}
CATEGORIES = {"B": "break-even within range", "N": "no break-even within the range", "M": "non-monotone",
              "R": "established ahead at the outermost level but not without shift", "U": "no advantage established at zero shift; break-even undefined",
              "Z": "no advantage at zero shift on the curve's own pairs"}  # 8.5's table
NOMINAL = "established ahead of the tuned heuristic"  # C2.2 keeps its words in S4
S4 = ((CATEGORIES["R"], "found above the planner at the 99.4% level at the outermost level but not \1 ahead without shift"),
      ("no advantage established at zero shift", "no advantage \1 at zero shift"),
      ("no advantage established without shift or at", "no advantage \1 without shift or found at the 99.4% level at"),
      ("moved ahead from", "moved above the planner from"),
      ("was not established ahead at", "was not found above the planner at the 99.4% level at"),
      ("was established ahead at", "was found above the planner at the 99.4% level at"),
      ("the tuned heuristic was established ahead.", "the planner was found above the trained policy at the 99.4% level."),
      ("the tuned heuristic was not established ahead.", "the planner was not found above the trained policy at the 99.4% level."),
      ("the trained policy was established ahead.", "the trained policy was found above the planner at the 99.4% level."),
      ("the trained policy was not established ahead,", "the trained policy was not found above the planner at the 99.4% level,"),
      ("and not an established result", "and not a result found at the 99.4% level"),
      ("the trained policy ahead at", "the trained policy above the planner at"),
      ("the tuned heuristic ahead at", "the planner above the trained policy at"),
      ("neither arm ahead at", "neither arm above the other at"),
      ("two scales established opposite changes", "two scales found opposite changes at the 99.4% level"),
      ("one scale alone established a change", "one scale alone found a change at the 99.4% level"),
      ("the two established opposite changes", "the two found opposite changes at the 99.4% level"),
      ("established", "found at the 99.4% level"), ("the tuned heuristic", "the planner"), ("\1", "established"))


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


def category_sentences(points, x, family, direction, ahead, last, supported, *, c21, boot=None, other="heuristic", voice=secondary, outermost=True):
    """8.6's sentence for the category, then the one for the outermost level, left out in the abstract, and the one for H4b where they
    are not in it."""
    category, crossings = categorise(points, x, ahead, last == "above")
    words = {"family": FAMILIES[family], "direction": direction, "c21": c21, "first": num(points[0]), "delta": DELTA,
             "nominal": factor(family, direction, 0.0), "extreme": factor(family, direction, x[-1]),
             "s": ", ".join(factor(family, direction, s) for s in crossings)}
    name = "N, H4b" if category == "N" and supported else "R, no crossing" if category == "R" and not crossings else category
    if category == "B":
        words["ends"] = " to ".join("beyond the range" if e is None else factor(family, direction, e) for e in (boot["lo"], boot["hi"]))
        words["beyond"] = f"{100 * boot['beyond']:.1f}%"
    out = [WORDS[name].format(**words)]
    at_the_end = f"last {last}" if last else {"N": "last not above", "B": "last not below"}.get(category)
    if outermost and category != "R" and at_the_end:
        out.append(WORDS[at_the_end])
    if supported and category != "N":
        out.append(WORDS["H4b too" if category == "B" else "H4b on this curve"].format(**words))
    return [voice(s, other) for s in out] if voice else out


def tally(curves):
    """8.6's counts, which add up to the number of family-directions that ran."""
    joint = Counter(c.main.joint for c in curves if c.main.n)
    kinds = Counter(c.main.category or "none" for c in curves)
    parts = [f"{kinds['B']} showed a break-even within the range", f"{kinds['N']} none within the range",
             f"{kinds['R']} an advantage established at the outermost level but not without shift",
             f"{kinds['U']} no advantage established without shift or at the outermost level"]
    parts += [f"{kinds['Z']} an estimated advantage at or below zero without shift on the curve's own pairs"] if kinds["Z"] else []
    text = join([*parts, f"{kinds['M']} a non-monotone curve"])
    text += f", and {kinds['none']} had no pair left and so no result" if kinds["none"] else ""
    return {"n": len(curves), "down": joint["declined"], "up": joint["rose"], "one": joint["one"], "opposite": joint["opposite"],
            "h4b": sum(c.main.supported for c in curves), "categories": text}


def shifts(keys):
    return [f"{FAMILIES[k.split()[0]]} moved {k.split()[1]}" for k in keys]


def summary(curves, held, cut=None, abstract=False):
    """8.6's summary, over all family-directions that ran and without those that move a held input (4.3). cut: {family-direction that did not
    run: the decision}. The abstract has no counts by category, since R rests on a test that never stands there (7.5)."""
    if abstract and curves[0].data.b != "heuristic":
        return []
    out = [WORDS["summary"].format(**tally(curves))]
    left = [c.key for c in curves if c.key in held]
    if left:
        out.append(WORDS["summary without"].format(held=join(shifts(left)), **tally([c for c in curves if c.key not in held])))
    if abstract:
        out = [s[:s.index(" By category")] for s in out]
    if cut:
        out.append(WORDS["not run"].format(cut=", ".join(f"{name} ({cut[k]})" for k, name in zip(cut, shifts(cut), strict=True))))
    return [secondary(s, curves[0].data.b) for s in out] + ([WORDS["of H4"]] if curves[0].data.b == "heuristic" else [])


def once(texts, before=()):
    """5.4's sentence beside practical equivalence stands once in a text, after the first that it is about. before: what the text has already."""
    said = [*before, *texts]
    return [s for i, s in enumerate(texts, len(before)) if s != WORDS["smaller"] or s not in said[:i]]


def figures_of_7_8(log, families, sens):
    """7.8's figures for each comparison of H2 and H1 that is asked for: the record of a run that is an input or, where no such run holds one, the
    ID of the decision that has it (13.2). What is lacking is refused before any result: later the refusal would tell the outcome."""
    out = {}
    for family, names in (("H2", ("C2.1", "C2.2")), ("H1", log.config["h1"])):
        if family in families:
            recorded = log.config.get("sensitivity", {}).get(family)
            if recorded:
                log.decision(recorded)
            elif not set(names) <= sens.keys():
                raise R.Refused(f"7.8's figures for {family} stand in no run that is an input, and the configuration's `sensitivity` names no decision "
                                "that records them (7.8, 13.2)")
            out |= {name: sens.get(name, recorded) for name in names}
    if log.config.get("late_raise"):
        for m in log.config["h1"]:
            if isinstance(out.get(m), dict) and out[m]["n"] != tested_step(log.config):
                raise R.Refused(f"7.8's figure for {m} was worked out for {out[m]['n']} pairs, and H1 is tested on {tested_step(log.config)} (7.8, 9.6)")
    return out


def detectable(r, study):
    """7.8's detectable difference with the pairs that it was worked out for and, if fewer are left, how many. r: as figures_of_7_8 has it."""
    n, (figure, planned) = study.main.n, (f"the value recorded in {r}", len(study.data.pairs)) if isinstance(r, str) else (num(r["mde"]), r["n"])
    return f"{figure} with {planned} pairs" + (f", of which {n} {'was' if n == 1 else 'were'} left" if n < planned else "")


def h2_sentences(heuristic, pto, sens, markdowns=True, abstract=False):
    """13.2's sentences for H2. sens: 7.8's figures, {"C2.1": {mde, power, n}, or the decision that has them, ...}. markdowns: false if no perishable
    SKU has a price below list (13.5). abstract: as the abstract has them. If a comparison has no pair left, 13.2's sentence on the other arm stands
    where there is one for its outcome (12.10, A10)."""
    arms = {"heuristic": (heuristic, "C2.1"), "pto": (pto, "C2.2")}
    tuned = {"heuristic": "the tuned heuristic", "pto": "the tuned planner"}
    short = {"heuristic": "the heuristic", "pto": "the planner"}
    lead = {arm: s.main.lead for arm, (s, _) in arms.items()}
    by = {kind: [arm for arm in arms if lead[arm] == kind] for kind in ("ahead", "behind", "neither")}
    if len(by["ahead"]) == 2:
        out = [WORDS["H2 holds"].format(markdowns=" with expiry-triggered markdowns" if markdowns else "", **{arm: s.figures() for arm, (s, _) in arms.items()})]
    elif by["behind"]:
        by["behind"].sort(key=lambda arm: arms[arm][0].main.estimate)  # the larger lead first
        first = WORDS["H2 behind"].format(arms=" and ".join(tuned[arm] for arm in by["behind"]),
                                          figures="; ".join(arms[arm][0].figures(turned=True) for arm in by["behind"]))
        first += "".join(WORDS["H2 split"].format(arm=short[arm], figures=arms[arm][0].figures()) for arm in by["ahead"])
        first += "".join(WORDS["H2 behind one"].format(arm=short[arm], figures=arms[arm][0].figures()) for arm in by["neither"])
        out = [first + "."]
    elif not by["neither"]:  # ahead of one, and the other has no pair left
        if abstract:
            return []
        out = []
    else:
        name = "either tuned classical arm" if len(by["neither"]) == 2 else {**short, "heuristic": "the tuned heuristic"}[by["neither"][0]]
        first = WORDS["H2 unclear"].format(arm=name, figures="; ".join(arms[arm][0].figures() for arm in by["neither"]))
        out = [first + "".join(WORDS["H2 ahead of one"].format(arm=short[arm], figures=arms[arm][0].figures()) for arm in by["ahead"]) + "."]
    for arm, (s, name) in arms.items():
        size = s.equivalence()
        if lead[arm] == "neither" and not size:
            if not s.main.able:
                size = [WORDS["no sensitivity"].format(arm=NAMES[arm], delta=DELTA) + " " + WORDS["too few"].format(pairs=n_pairs(s.main.n))]
            elif not (abstract and by["behind"]):  # there it is printed in the results
                r = sens[name]
                power = f"the value recorded in {r}" if isinstance(r, str) else f"{r['power']:.3f}, both worked out on development worlds"
                size = [WORDS["sensitivity"].format(arm=NAMES[arm], delta=DELTA, mde=detectable(r, s), power=power)]
        out += [*size, *s.taken_back(), *s.flags(abstract)]
    return once(out) + could_not_check([i for s, _ in arms.values() for i in s.unchecked()], among=2)


def h1_sentences(studies, models, sens, why, gap_named, abstract=False, wide=None, untested=None):
    """13.2's sentences for H1 (W12), after those for H2. studies: {model: Study}, in the list's order; why: the reasons of a model
    without a pair; gap_named: whether the sentence before names the gap. If H1 is not supported, a model that the policies lead has no
    sentence, and what follows its result stands in the results alone. wide: {model: the comparison on all pairs played}, if a late raise of the cap brought
    pairs that are not tested; untested: the decision by whose step H1 is not tested (9.6)."""
    def nothing(m):
        """The sentence on a model without a tested pair."""
        if not (wide and wide[m].main.n):
            return WORDS["H1 none"].format(model=models[m]["name"], reasons=join(why[m]))
        if untested:
            return WORDS["H1 untested"].format(model=models[m]["name"], decision=untested)
        return WORDS["H1 unconfirmed"].format(model=models[m]["name"], reasons=join(why[m]))
    out = []
    empty = {m for m, s in studies.items() if s is None or not s.main.n}
    by = {kind: [m for m in studies if m not in empty and studies[m].main.lead == kind] for kind in ("ahead", "behind", "neither")}
    if len(by["ahead"]) == len(studies):
        out.append(WORDS["H1 holds"].format(models="; ".join(f"{models[m]['name']}, {models[m]['date']}" for m in studies)))
        for m in studies:
            out += remarks(studies[m], abstract)
        named = studies
    else:
        for m in sorted(by["behind"], key=lambda m: studies[m].main.estimate):
            out.append(WORDS["H1 behind"].format(model=models[m]["name"], date=models[m]["date"], figures=studies[m].figures(turned=True)))
            out += remarks(studies[m], abstract)
        for m in by["neither"]:
            out.append(WORDS["H1 unclear"].format(model=models[m]["name"], clause=unclear(studies[m], sens, m)))
            out += remarks(studies[m], abstract) + ([] if abstract else for_the_title(studies[m]))
        named = by["behind"] + by["neither"]
        if not abstract:
            for m in by["ahead"]:
                out += remarks(studies[m])
            named = [m for m in studies if m not in empty]
        out += [nothing(m) for m in studies if m in empty]
    for m, s in (wide or {}).items():
        theirs = next((x for x in states(s) if x.main.n and x.main.ends[1] is not None and x.main.ends[1] < 0), None)  # 7.2's interval, wholly on the model's side
        if theirs and m not in by["behind"]:
            out.append(WORDS["H1 all pairs"].format(model=models[m]["name"], figures=theirs.figures(turned=True), N="N"))
    out += could_not_check([i for m in studies if m in named for i in studies[m].unchecked()], among=len(named))
    if not gap_named:
        i = next((i for i, s in enumerate(out) if "more of the gap" in s), None)
        if i is not None:
            out[i] = out[i].replace("more of the gap", "more of " + GAP, 1)
    return once(out)


def unclear(study, sens, model):
    """How 13.2's sentence on a model that is not distinguished ends: the first that applies of (a) to (d)."""
    n = study.main.n
    if study.equivalence():
        return ""
    if not study.main.able:
        return "; " + WORDS["fewer than six"].format(pairs=n_pairs(n))
    if n == 6:
        return "; " + WORDS["six"]
    if isinstance(sens[model], str):
        return " " + WORDS["on record"].format(figures=study.figures(), decision=sens[model])
    return "; " + WORDS["detect"].format(mde=detectable(sens[model], study))


def remarks(study, abstract=False):
    """What follows a sentence on one arm or model, in 7.6's order: practical equivalence, the arm's own errors, the reruns."""
    return [*study.equivalence(), *study.taken_back(), *study.flags(abstract)]


SERVED = ("its episodes could not be made again", "it was no longer served")  # W2: only a decision can say either


TWICE = "its episodes twice lost days to technical failures"


def reasons(data, causes, said):
    """W2's reasons why a comparison has no pair, every one that holds for at least one pair (point 6). causes: {pair: (cause,
    decision or None)} of the second arm's missing episodes; said: {decision: its own reason, if it is one of SERVED}."""
    found, decisions, removed = set(), {}, {}
    for i, pair in enumerate(data.pairs):
        if pair in causes:
            cause, d = causes[pair]
            if cause == REMOVED:
                removed[d] = None
            elif d in said:
                found.add(said[d])
            elif d:
                decisions[d] = None
            if cause in ("not-run", "budget-stop"):
                found.add("the budget ran out")
            elif cause == OWN:
                found.add("its episodes were lost to a programming error")
            elif not d:
                found.add(TWICE)
        if np.isnan(data.profit[data.a][i]).all() or np.isnan(data.naive[i]).any() or np.isnan(data.oracle[i]).any():
            found.add("episodes of the trained policies or of the reference arms were missing on its pairs")
        elif (data.oracle[i] - data.naive[i] <= 0).any():
            found.add("the reference gap was not above zero on its pairs")
    order = [*SERVED, "the budget ran out", TWICE, "its episodes were lost to a programming error", *(
        f"files of its episodes had been removed or changed ({', '.join(x)})" for x in [removed] if x), "a decision",
             "episodes of the trained policies or of the reference arms were missing on its pairs",
             "the reference gap was not above zero on its pairs"]
    if removed:
        found.add(f"files of its episodes had been removed or changed ({', '.join(removed)})")
    if decisions:
        found.add("a decision")
    return [f"a decision left its episodes out ({', '.join(decisions)})" if r == "a decision" else r for r in order if r in found]


def ahead_for_the_title(study):
    """7.1, 10.4 and 13.4: the first way in which the test that favours the model rejects, or None. The model's own errors stay out in each. Its removed files
    are out or at its highest NS, ppo's own errors out or at ppo's lowest, ppo's removed files too, and a result that is still on file out or back."""
    data, model = study.data, study.data.b
    if study.main.down is None:
        return None
    if study.main.down.first:
        return Way()
    gone = {arm: [(arm, int(j), which) for j in np.flatnonzero(data.removed[arm].any((0, 2)))] for arm, which in ((model, HIGH), (data.a, LOW))}
    for known, theirs, ours, own in product((False, True) if data.known else (False,), ((), tuple(gone[model])), ((), tuple(gone[data.a])),
                                            ((), (data.a,)) if data.own[data.a].any() else ((),)):
        way = Way(own, theirs + ours, known)
        if way != Way() and p_values(scored(data, MAIN, *way).own[:, 0])[1] <= study.alpha:
            return way
    return None


def for_the_title(study):
    """7.1's and 10.4's sentence where a model counts as ahead for the title only with episodes scored that are missing, for the results. A result that is still
    on file has none in the protocol (U6). If it does so under an earlier closing note alone, the sentence says under which."""
    if study.under:
        *earlier, last = study.under.items()
        said = for_the_title(last[1]) or [f"{label[0].upper()}{label[1:]}, {s[0].lower()}{s[1:]}" for label, x in earlier for s in for_the_title(x)]
        return said[:1]
    way, data = ahead_for_the_title(study), study.data
    if not way or way == Way() or way.known:
        return []
    ok, arms = scored(data, MAIN, *way).ok, (data.b, data.a)
    said = [f"{episodes(int(data.removed[arm][ok].sum()))} of {arm if arm == data.a else study.name(arm)} whose files had been removed or changed "
            f"({', '.join(sorted({*data.decided[arm][ok][data.removed[arm][ok]]}))}) scored at its {which} result"
            for arm, which in dict.fromkeys((arm, which) for arm, _, which in way.files)]
    if way.own:
        n = int(data.own[data.a][ok].sum())
        said.append(f"the {n} that {data.a} lost to its own errors at its lowest" if said else
                    f"{episodes(n)} that {data.a} lost to its own errors scored at its lowest result")
    return [WORDS["no lead for the title"].format(episodes=" and ".join([said[0], *(x if x.startswith("the ") else f"the {x}" for x in said[1:])]),
                                                  model=study.name(arms[0]))]


def title(c21, c22, models, needs_h1=TITLE_NEEDS_H1):
    """13.4: whether a title may say that training beats tuning, and that it beats prompting (W23). H1 has to be tested against every model on the list, with six
    pairs at least, and no model may count as ahead, under any closing note that counts (10.3)."""
    h2 = c21.main.lead == c22.main.lead == "ahead"
    none_ahead = bool(models) and all(s is not None and all(x.main.able and ahead_for_the_title(x) is None for x in states(s)) for s in models.values())
    prompting = not needs_h1 or all(s is not None and s.main.lead == "ahead" for s in models.values())
    return {"tuning": h2 and none_ahead, "prompting": h2 and none_ahead and prompting}


# ------------------------------------------------------------------------------------- 7.8: what H2 and H1 can detect
GRID = (0.05, 0.10, 0.15, 0.20, 0.30)  # the values of sigma_d in its tables


def detectable_h2(sigma, n=120):
    """H2's minimum detectable difference, and the power of its equivalence test at a true difference of zero."""
    z = norm.ppf(1 - ALPHA["H2"])
    return float((z + norm.ppf(0.80)) * sigma / math.sqrt(n)), max(0.0, float(2 * norm.cdf(DELTA * math.sqrt(n) / sigma - z) - 1))


def detectable_h1(sigma, n):
    """None at six pairs: there the test rejects only if all six differences have one sign."""
    return None if n <= 6 else 2.80 * sigma / math.sqrt(n)


def h1_table(n):
    """7.8's table for H1 over sigma_d, which is arithmetic on its formula and no data. n: the planned pairs."""
    return [{"sigma_d": f"{s:.2f}", "pairs": n, "detectable_difference": "" if (mde := detectable_h1(s, n)) is None else num(mde)} for s in GRID]


def sensitivity(d, family, n=120):
    """7.8's record from the dev pairs' differences d: the estimate, with the table over sigma that it is marked on."""
    if len(d) < 2:
        raise R.Refused(f"7.8's standard deviation needs two differences, and the runs given hold {len(d)}")
    sigma = float(np.std(d, ddof=1))

    def row(s):
        mde, power = detectable_h2(s, n) if family == "H2" else (detectable_h1(s, n), None)
        return {"sigma": s, "mde": mde, "power": power}
    return {**row(sigma), "n": n, "dev_pairs": len(d), "table": [row(s) | {"estimate": s == sigma} for s in sorted({*GRID, sigma})]}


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
    wide: dict = field(default_factory=dict)       # the same on all pairs played, secondary, where a late raise of the cap brought pairs that are not tested (9.6)
    curves: dict = field(default_factory=dict)     # other arm: {family and direction: Curve}
    verdicts: dict = field(default_factory=dict)   # family: supported, or not and why
    sentences: list = field(default_factory=list)  # {place, where, text}; where: results, or abstract for the wording it has there
    used: set = field(default_factory=set)         # the runs whose records enter a result
    title: dict = field(default_factory=dict)
    sens: dict = field(default_factory=dict)       # 7.8's figures for the comparisons of H2 and H1, or the decision that has them
    # What the other modules of analysis/ add to the same run. A name that this module uses too is an error.
    tables: dict = field(default_factory=dict)     # {name: rows}
    claims: dict = field(default_factory=dict)     # {key: the value as the paper prints it}
    groups: dict = field(default_factory=dict)     # how many items stand behind a figure (D-0307), for groups.json
    closed: dict = field(default_factory=dict)     # what may not be public (D-0307), for blobs/closed.json
    first: bool = False                            # whether this is the state under a block's first closing note (10.3; event 3514)
    above: set = field(default_factory=set)        # the episodes above their pair's hindsight bound that a decision lets through
    stopped: list = field(default_factory=list)    # 10.3: the closing notes that count and under which the analysis stops, with the reason


def above(profit, bound):
    """D-0345, point 4. The tolerance is the runner's own."""
    return profit > bound + 1e-8 * max(1.0, abs(profit))


def no_bound(c):
    """Why no figure may read the hindsight bound, or "": `above_bound` {episode: the decision that hindsight's fault cannot be repaired} takes every
    such figure away, on all pairs, and no episode leaves (event 3453, E26)."""
    named = set(c.log.config.get("above_bound", {}).values())
    for d in named:
        c.log.decision(d)
    return f"not available ({', '.join(sorted(named))})" if named else ""


def stop_above(over, config):
    """The stop of D-0345: an episode earned more than the hindsight bound of its pair. It names them and gives no profit."""
    if over:
        raise R.Refused(f"{episodes(len(over))} {'is above the hindsight bound of its pair' if len(over) == 1 else 'are above the hindsight bound of their pairs'}: "
                        f"{', '.join(over)}. A beaten bound is a fault to repair first (D-0345" + (
                            "), and under the fallback no decision passes it (4.5)" if config.get("fallback") else "; event 3453, E26)"))


def hold_to_bound(res, c, found):
    """Stops unless the configuration's `above_bound` names each of these episodes. found: those above their bound, as R.show names them, on a dev world
    with " of <its run>". Under 5.4's fallback none passes: the bound is the normaliser there, and what follows is an amendment (4.5)."""
    named = {} if c.log.config.get("fallback") else c.log.config.get("above_bound", {})
    over = sorted(found - named.keys())
    stop_above(over, c.log.config)
    res.above |= found


def of_closed_blocks(c):
    """The checked records of closed blocks alone: before a block is closed none of its profits is read (10.3). It comes before fallback(), whose bound in the
    place of a planner's episode need not stand on a list."""
    def put(found):
        return {k: v for k, v in found.items() if c.closed.get(c.log.listed[k][0], "open") is None}
    return replace(c, records=put(c.records), missing=put(c.missing))


def held_to_the_bound(c):
    """Every record that counts in the closed blocks of this run against the bound of its pair."""
    read = of_closed_blocks(c).records
    bounds = {k[1:3]: r["hindsight_bound"] for k, r in read.items() if k[0] == "hindsight"}
    held = [k for k in read if k[1:3] in bounds]
    return {"compared": len(held), "without_a_bound": len(read) - len(held), "above": sorted(R.show(k) for k in held if above(read[k]["profit"], bounds[k[1:3]]))}


def as_planner(r):
    return r | {"arm": "oracle", "profit": r["hindsight_bound"]}


def fallback(c):
    """5.4: the checked records with the hindsight bound in the place of the reference planner's profit, if the configuration's `fallback` names the
    decision for it (4.5). They keep hindsight's run, so hindsight's runs are the inputs. Otherwise the records as they are."""
    if not (d := c.log.config.get("fallback")):
        return c
    c.log.decision(d)

    def put(found, change):
        return {k: v for k, v in found.items() if k[0] != "oracle"} | {("oracle", *k[1:]): change(v) for k, v in found.items() if k[0] == "hindsight"}
    return replace(c, records=put(c.records, as_planner), missing=put(c.missing, tuple))


def not_available(c, arm):
    """What an arm's row says in the place of its figures (D34; E26), or ""."""
    if c.log.config.get("fallback") and arm in ("oracle", "oracle-list"):
        return f"not available ({c.log.config['fallback']})"
    return no_bound(c) if arm == "hindsight" else ""


RECOUNTS = {"llm-v1": ("llm-", "T4.9"), "sft-v1": ("sft-", "the recount of sft-v1")}  # event 3644: T4.9 reads API logs, and the sft- arms call no API


def not_yet(c, *arms):
    """What a row with a model's score says until the fallback days of its campaign are counted again (D32), or "". The configuration's `recount_models` has
    that count for each campaign, and one that does not hold is refused."""
    waits = []
    for campaign, (start, words) in RECOUNTS.items():
        if not any(arm.startswith(start) for arm in arms):
            continue
        entry, b = c.log.config.get("recount_models", {}).get(campaign), R.block(campaign, start)
        if not entry or not R.recount(c.log, campaign, entry, (R.closing_notes(c.log, (b,))[b][-1].event["seq"], "the closing note of its block"), [
                {r["run_id"] for k, r in c.records.items() if k[0] == arm and c.log.listed[k][0] == b} for arm in sorted({x["arm"] for x in c.log.lines[b]})]):
            waits.append(words)
    return f"days on which a fallback acted: not yet counted again ({join(waits)})" if waits else ""


def without_its_number(key):
    """A claim's key as a refusal names it: how many sentences stand in a place can tell an outcome (T3.7d, D53)."""
    return re.sub(r"\.\d+\.of\.\d+$", "", key)


def reworded(what, config, at=()):
    """4.5: under the fallback, every text with the words that its decision fixes, `fallback_words` {phrase: phrase}. The share rerun's own name comes
    first (D18). A text that still names the reference planner or its gap is refused, with its place and not the text, which can hold an outcome (T3.7d, D53)."""
    if not config.get("fallback"):
        return what
    if isinstance(what, dict):
        return {k: reworded(v, config, (*at, without_its_number(str(k)))) for k, v in what.items()}
    if isinstance(what, list):
        places = [f"{v['place']} ({v['where']})" if isinstance(v, dict) and {"place", "where"} <= v.keys() else str(i) for i, v in enumerate(what, 1)]
        return [reworded(v, config, (*at, place)) for v, place in zip(what, places, strict=True)]
    if isinstance(what, str):
        for old, new in {"share of the reference planner's": "share of the hindsight bound's", **config.get("fallback_words", {})}.items():
            what = what.replace(old, new)
        if left := [x for x in ("reference planner", "reference gap", "naive-to-oracle") if x in what]:
            raise R.Refused(f"under the fallback a text still says {left[0]!r}, and `fallback_words` has nothing for it (4.5). It stands in {', '.join(at)}")
    return what


def gather(c, a, b, pairs, worlds, used, names):
    """The two arms and the anchors on these pairs. worlds: for each level {base world ID: world ID}; its shift size is the key. hindsight is always
    its bound and never its own episode's profit (5.4)."""
    where = [[(world[base], seed) for world in worlds.values()] for base, seed in pairs]

    def values(arm):
        what, seeds = "hindsight_bound" if arm == "hindsight" else "profit", R.PPO_SEEDS if arm == "ppo" else (None,)
        keys = [[[(arm, *place, k) for k in seeds] for place in row] for row in where]
        used.update(c.records[k]["run_id"] for row in keys for cell in row for k in cell if k in c.records)
        said = [[[("", "") if k in c.records else c.missing.get(k, ("not on the list", "")) for k in cell] for cell in row] for row in keys]
        cause, by = (np.array([[[str(k[i] or "") for k in cell] for cell in row] for row in said], object) for i in (0, 1))
        found = np.array([[[c.records[k][what] if k in c.records else np.nan for k in cell] for cell in row] for row in keys], float)
        known = [((i, j, s), x[what]) for i, row in enumerate(keys) for j, cell in enumerate(row) for s, k in enumerate(cell) for x in c.on_file.get(k, ())]
        return *(x.reshape(len(pairs), len(worlds), len(seeds)) for x in (found, cause, by)), known

    profit, cause, by, known = zip(*(values(arm) for arm in (a, b)), strict=True)
    naive, oracle, bound = (values(arm)[0][..., 0] for arm in ("naive", "oracle", "hindsight"))
    gone = no_bound(c)
    return Data(a, b, pairs, dict(zip((a, b), profit, strict=True)), dict(zip((a, b), cause, strict=True)), naive, oracle,
                np.full_like(bound, np.nan) if gone else bound, np.array(list(worlds), float), names, gone,
                "hindsight" if c.log.config.get("fallback") else "oracle", dict(zip((a, b), by, strict=True)), dict(zip((a, b), known, strict=True)))


def tested_step(config):
    """The number of pairs on which H1, H3 and H5 are tested: those that are played or, after a late raise of the cap, those of the step without it (9.6)."""
    return config["late_raise"]["pairs"] if config.get("late_raise") else config.get("p_llm")


def before_the_raise(log):
    """9.6: `late_raise`, held against its decisions, or None."""
    if not (late := log.config.get("late_raise")):
        return None
    n, played, step, by = late["pairs"], log.config.get("p_llm"), log.decision(late["step"]), log.decision(late["raise"])
    if played is None or n > played:
        raise R.Refused(f"`late_raise` has more than the {played} pairs that are played (9.6)")
    for words, where in (("cut 7" if not n else f"{n} pairs", (step,)), (f"{played} pairs", (step, by))):
        if not any(re.search(rf"\b{words}\b", e["data"]["choice"]) for e in where):
            raise R.Refused(f"`late_raise`: «{words}» does not stand in {' or '.join(e['data']['id'] for e in where)} (9.6)")
    if odd := set(late["kept"]) - set(log.config["h1"]):
        raise R.Refused(f"`late_raise` says that the raise kept {', '.join(sorted(odd))}, which is not on H1's list (9.6)")
    return late


def of_the_step(name, pairs, late, log):
    """The pairs of a list that are tested: those of the step that the cap before the raise gives, its worlds with the seeds from 0 on (6, 9.6)."""
    if not late or not late["pairs"]:
        return [] if late else pairs
    worlds, n = set(late["worlds"]), late["pairs"]
    found = [(w, seed) for w, seed in pairs if w in worlds and seed < n / len(worlds)]
    if len(found) != n:
        raise R.Refused(f"{name} has {len(found)} of the {n} pairs of `late_raise` on its worlds with the seeds from 0 on (6, 9.6)")
    if worlds != {w for w, _ in pairs}:
        said = log.decision(late["subset"])["data"]["choice"] if late.get("subset") else ""
        if gone := [w for w in sorted(worlds) if w not in said]:
            raise R.Refused(f"`late_raise`: the decision on the subset of the test worlds does not name {', '.join(gone)} (6)")
    return found


def as_listed(c, families):
    """7.5: the models and comparisons of H1, H3 and C5.2 are those that T4.3's decision keeps, so those on the lists of blocks 2 and 3."""
    on = {b: {x["arm"] for x in c.log.lines.get(b, [])} for b in (2, 3)}
    for name, needs, what, of, kept in (
            ("h1", {"H1", "H5"}, "the prompted models on the list of block 3", (3,), [a for a in on[3] if a.startswith("llm-") and a != "llm-A-practice"]),
            ("h3", {"H3"}, "the comparisons whose two arms are on the lists of blocks 2 and 3", (2, 3), [n for n, two in H3.items() if {*two} <= on[2] | on[3]])):
        named = Counter(c.log.config[name]) + Counter((c.log.config.get("late_raise") or {}).get("h3", ()) if name == "h3" else ())  # 9.6: played, and secondary
        parts =[f"{words}{', '.join(sorted(x))}" for words, x in (("missing ", Counter(kept) - named), ("not there, or named twice, ", named - Counter(kept))) if x]
        if parts and needs & {*families}:
            raise R.Refused(f"the configuration's {name} differs from {what} (sha256 {' and '.join(c.log.hashes[b][:12] for b in of)}): {'; '.join(parts)} (7.5)")


def design(log):
    """({family-direction: how many levels}, how many shift seeds) from the decisions that fix them (8.2, 8.7), or None if the configuration has none."""
    counts = log.config.get("counts")
    for _, decision in counts.values() if counts else ():
        log.decision(decision)
    return counts and (counts["levels"][0], counts["shift_seeds"][0])


def as_designed(name, pairs, planned):
    """7.1: if the pairs read from the lists are not as many as the design has, no test of that family is computed."""
    if len(pairs) != planned:
        has = "the configuration has no p_llm" if planned is None else f"the design has {planned}"
        raise R.Refused(f"{name} has {len(pairs)} planned pairs on its list, and {has} (7.1)")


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
    if unnamed := [d for d in dict.fromkeys(c.log.config["stale"].values()) if d not in c.log.config.get("reviewed", {})]:
        raise R.Refused(f"the configuration's `reviewed` does not name the review of {', '.join(unnamed)}, so nothing shows whether a new run started before it (7.1, 10.6). "
                        f"Add {', '.join(unnamed)} with the number of the ledger event that is the last of its reviews")
    as_listed(c, families)
    config, late, sens = c.log.config, before_the_raise(c.log), figures_of_7_8(c.log, families, sens or {})
    res = Results(sens=sens)
    hold_to_bound(res, c, set(held_to_the_bound(c)["above"]))
    notes = {b: R.binding(c, b) for b in blocks(families)}
    ends = {b: R.closing_notes(c.log, (b,))[b][-1].event for b in notes}
    dates = dated([*ends.values(), *(n.event for found in notes.values() for n, *_ in found)])
    res.stopped = [{"block": b, "closing_note": dates[n.event["seq"]], "why": why} for b, found in notes.items() for n, why, _ in found if why]

    @lru_cache(None)
    def earlier(family):
        """[(how a sentence names it, the checked records)] of every combination of notes that counts for the blocks of this family, the last notes left out, how
        it names those, and the decisions on the corrections. Runs that started before a repair was reviewed and had been seen double them (7.1)."""
        found, early = R.under_notes(whole, {b: notes[b] for b in READS[family]}), {}
        for k, record, run in whole.early:
            if run.early["seen"] and whole.log.listed[k][0] in READS[family]:
                early.setdefault(k, (record, run))
        moved_on = [b for b in READS[family] if any(b in u.notes for u in found)]
        named = [(named_notes([(b, dates[n.event["seq"]], bool(why)) for b in moved_on for n, why in [u.notes.get(b) or (R.closing_notes(whole.log, (b,))[b][-1], None)]]),
                  u.checked) for u in found]
        now, by = named_notes([(b, dates[ends[b]["seq"]], False) for b in moved_on]) if found else "", [d for u in found for d in u.by]
        if early:  # 7.1: the early scores in the place of the later ones, under every closing note that counts
            res.used.update(run.id for _, run in early.values())
            by += [run.early["decision"] for _, run in early.values()]
            named += [(f"{label} and with {TOO_EARLY}" if found else EARLY, replace(x, records=x.records | {k: r for k, (r, _) in early.items()}, missing={
                k: why for k, why in x.missing.items() if k not in early})) for label, x in [*named, (now, whole)]]
            now = now or LATER
        for _, x in named:
            hold_to_bound(res, x, set(held_to_the_bound(x)["above"]))
        return [(label, fallback(x)) for label, x in named], now, list(dict.fromkeys(by))

    def under_all(family, make):
        """What make gives for the checked records, held to every closing note that counts for this family."""
        last, (found, now, by) = make(c, res.used), earlier(family)
        return under_each(last, {**{label: make(x, set()) for label, x in found}, now: last}, by) if found else last

    whole, c = c, fallback(c)
    models = config["models"]
    names = {arm: m["name"] for arm, m in models.items()}

    def compared_on(name, a, b, pairs, alpha):
        return under_all(f"H{name[1]}", lambda c, used: compare(gather(c, a, b, pairs, {0.0: {w: w for w, _ in pairs}}, used, names), alpha))

    def study(name, a, b, pairs, alpha):
        if name.startswith("C2."):
            as_designed(name, pairs, TEST_WORLDS * TEST_SEEDS)
        else:
            as_designed(name, pairs, config.get("p_llm"))
            tested = of_the_step(name, pairs, late, c.log)
            if tested != pairs:
                res.wide[name] = compared_on(name, a, b, pairs, POINTS)
            pairs = tested
        res.studies[name] = compared_on(name, a, b, pairs, alpha)
        return res.studies[name]

    def say(place, texts, abstract=()):
        res.sentences += [{"place": place, "where": where, "text": t} for where, said in (("results", texts), ("abstract", abstract)) for t in said]

    def rest(family, found, cut=None):
        """H3 and H5. 13.2 has no sentence for their results, so what is written is what follows one."""
        res.verdicts[family] = standing(family, found, cut)
        for name, s in found.items() if is_judged(res.verdicts[family]) else ():
            say(f"{family} {name}", after(s))

    if "H2" in families or "H4" in families:
        c21, c22 = (study(n, "ppo", arm, base_pairs(c, 1, ("ppo", arm)), ALPHA["H2"]) for n, arm in (("C2.1", "heuristic"), ("C2.2", "pto")))
    if "H2" in families:
        say("H2", *(h2_sentences(c21, c22, sens, config.get("markdowns", True), abstract) for abstract in (False, True)))
        res.verdicts["H2"] = verdict([c21, c22], {s.data.b: reasons(s.data, causes(c, s.data.b, s.data.pairs), told(config)) or ["it is not on the list"]
                                                  for s in (c21, c22) if not s.main.n})
    if "H1" in families:
        found = {m: study(f"C1 {m}", "ppo", m, base_pairs(c, 3, (m,)), ALPHA["H1"]) for m in config["h1"]}
        wide = {m: res.wide[f"C1 {m}"] for m in found if f"C1 {m}" in res.wide}
        without = {m: (wide.get(m, s) if late and not late["pairs"] else s).data for m, s in found.items() if not s.main.n}  # after cut 7 no pair is tested
        why = {m: reasons(d, causes(c, m, d.pairs), told(config)) for m, d in without.items()}
        first = res.sentences[0]["text"] if res.sentences else ""
        so_far = [x["text"] for x in res.sentences if x["where"] == "abstract"]  # the abstract is one text
        untested = late["step"] if late and not late["pairs"] else None
        texts, abstract = (h1_sentences(found, models, sens, why, GAP in first, x, wide, untested) for x in (False, True))
        say("H1", texts + [WORDS["H1 kept"].format(model=names[m], decision=late["raise"]) for m in (late["kept"] if late else ())], once(abstract, so_far))
        res.verdicts["H1"] = (f"not supported: not tested, since six pairs no longer fitted into the budget as it stood before its raise (9.6, {untested})" if untested
                              else verdict(found.values()))
        if "H2" in families:
            res.title = title(c21, c22, found)
    if "H3" in families:
        if config["h3_descriptive"]:
            c.log.decision(config["h3_descriptive"])  # 10.9: each cut is a decision
        rest("H3", {n: study(n, *H3[n], base_pairs(c, 3, (H3[n][1],)), alpha_h3(config["h3"])) for n in H3 if n in config["h3"]}, config["h3_descriptive"])
        for n in late["h3"] if late else ():  # 9.6: what only the raise kept is played, and is secondary
            pairs = base_pairs(c, 3, (H3[n][1],))
            as_designed(n, pairs, config["p_llm"])
            res.wide[n] = compared_on(n, *H3[n], pairs, POINTS)
    if "H4" in families:
        ran = {(f, d): found for f, d in DIRECTIONS if (found := shift_worlds(c, f, d))}
        cut = {f"{f} {d}": config.get("cut", {}).get(f"{f} {d}") for f, d in DIRECTIONS if (f, d) not in ran}
        if not ran or None in cut.values() or config.get("cut", {}).keys() - cut.keys():
            raise R.Refused("each of the nine family-directions is on block 4's list, or in the configuration's `cut` with the decision (8.6, 10.9), "
                            f"and one at least ran. On the list: {', '.join(map(' '.join, ran)) or 'none'}")
        for name in cut.values():
            c.log.decision(name)
        for other, nominal in (("heuristic", c21), ("pto", c22)):
            res.curves[other], kept = {}, {id(c): states(nominal)[-1]}

            def without_shift(c, base=nominal, kept=kept):
                """C2.1 or C2.2 in the state of these records, worked out once for all its curves."""
                if id(c) not in kept:
                    data = base.data
                    kept[id(c)] = compare(gather(c, data.a, data.b, data.pairs, {0.0: {w: w for w, _ in data.pairs}}, set(), names), base.alpha)
                return kept[id(c)]
            for (family, direction), (pairs, worlds) in ran.items():
                x = under_all("H4", lambda c, used, a=(other, pairs, worlds, family, direction), of=without_shift: curve(
                    gather(c, "ppo", *a[:3], used, names), of(c), *a[3:]))
                res.curves[other][x.key] = x
                say(f"H4 {other} {x.key}", x.sentences(), x.sentences(abstract=True))
            say(f"H4 {other} summary", *(summary(list(res.curves[other].values()), config["held"], cut, abstract) for abstract in (False, True)))
        res.verdicts["H4"] = (f"supported for {sum(x.main.supported for x in res.curves['heuristic'].values())} of the {len(ran)} family-directions "
                              "that ran, of nine planned")
    if "H5" in families:
        pairs, against = base_pairs(c, 6, ("sft-small",)), {"C5.1": "sft-base", **{f"C5.2 {m}": m for m in config["h1"]}}
        rest("H5", {n: study(n, "sft-small", b, pairs, ALPHA["H5"]) for n, b in against.items()})
    return res


def standing(family, found, cut=None):
    """Section 1 on H3 and H5: descriptive if a decision under 10.9 made the family so, or if the pairs on its list are too few for its tests to
    reject. Pairs lost later do not change it (W11). Otherwise H3 has a verdict for each comparison, and H5 one (section 1, 7.5)."""
    few = [len(s.data.pairs) for s in found.values() if not could_reject(len(s.data.pairs), s.alpha)]
    if cut or few:
        return f"descriptive (10.9, {cut})" if cut else f"descriptive: with {min(few)} pairs planned, its tests could not reject (section 1)"
    if family == "H3" and found:
        return "; ".join(f"{name} {verdict([s]) if s.main.n else 'not supported: no pair left'}" for name, s in found.items())
    return verdict(found.values())


def after(study):
    """What follows a result that 13.2 has no sentence for: W11, W20, practical equivalence, the flags and event 2917's sentences."""
    few = [WORDS["too few"].format(pairs=n_pairs(study.main.n))] if study.main.n and not study.main.able else []
    return [*few, *remarks(study), *could_not_check(study.unchecked())]


def verdict(studies, why=None):
    """A family is supported if the first arm is ahead in every comparison on its list (section 1; W2). why: for H2, whose sentences do not say
    it, {arm without a pair left: the reasons}."""
    studies, why = list(studies), why or {}
    if not studies:
        raise R.Refused("a family without a comparison has no result")
    says = {"behind": "is ahead", "neither": "is not distinguished", "none": "has no pair left"}
    lacking = [f"{s.name(s.data.b)} {says[s.main.lead]}" + (f", because {join(why[s.data.b])}" if s.data.b in why else "")
               for s in studies if s.main.lead != "ahead"]
    if why:
        return f"not supported: {'; '.join(lacking)} (13.2 has no sentence for this)"
    return f"not supported: {join(lacking)}" if lacking else "supported"


def causes(c, arm, pairs):
    return {pair: c.missing[arm, *pair, None] for pair in pairs if (arm, *pair, None) in c.missing}


def told(config):
    return {d["id"]: d["reason"] for d in config["decisions"] if d.get("reason") in SERVED}


def shift_worlds(c, family, direction):
    """The base pairs of a family-direction's levels on block 4's list, and {shift size: {base world ID: world ID}} from 0 on. The levels, the
    pairs of each and the pairs of all together have to be as many as the design has (7.1)."""
    levels, pairs, name = {}, {}, f"{family} {direction}"
    for e in (e for x in c.log.lines[4] if x["arm"] in ("ppo", "heuristic", "pto") for e in x["episodes"]):
        if e["shift_family"] == family and e["variant"] is None:
            way, size = shift_size(family, e["shift_level"])
            if way == direction:
                levels.setdefault(size, {})[e["base_world_id"]] = e["world_id"]
                pairs.setdefault(size, set()).add((e["base_world_id"], e["eval_seed"]))
    if not pairs:
        return None
    together = set().union(*pairs.values())
    bases = {w for w, _ in together}
    if any(found.keys() != bases for found in levels.values()):
        raise R.Refused(f"the list has {name} at some level for some test worlds only (8.4)")
    if not (planned := design(c.log)):
        raise R.Refused(f"the configuration has no `counts`, so the levels of {name} cannot be held against the design (7.1)")
    if len(levels) != planned[0].get(name):
        raise R.Refused(f"{name} has {len(levels)} levels on its list, and the design has {planned[0].get(name)} (7.1)")
    for where, found in (*((f"{name} at level {j}", pairs[size]) for j, size in enumerate(sorted(pairs), 1)), (name, together)):
        as_designed(where, found, TEST_WORLDS * planned[1])
    return sorted(together), {0.0: {w: w for w in bases}} | dict(sorted(levels.items()))


# ------------------------------------------------------------------------------------------------------- output
def share(p):
    return "" if p is None else f"{p:.5f}"


def by_arm(found, show=share):
    """One value for each arm whose own errors are scored at its lowest result (7.1)."""
    return "; ".join(f"{arm}: {show(x)}" for arm, x in found.items())


def study_row(family, name, s, o, how=MAIN, sens=None, judged=True):
    """One row of the results table. Every number is printed here, so the paper prints what the run produced. judged: false for a family that is
    descriptive. Its row keeps the numbers and calls nothing ahead, not distinguished or equivalent."""
    row = {"family": family, "comparison": name, "how": how.name, "first": s.data.a, "second": s.data.b, "alpha": f"{s.alpha:.7f}", "pairs": o.n,
           "result": "descriptive" if o.n and not judged else {
               "ahead": f"{s.data.a} ahead", "behind": f"{s.data.b} ahead", "neither": "not distinguished", "none": "no result"}[o.lead],
           "mark": mark(o)}
    if "ppo" in s.data.profit:
        row["pairs_with_a_seed_missing_otherwise"] = missing_otherwise(s.data)
    digits = 1 if how.scale == "raw" else 3
    if o.n:
        row |= {"difference": num(o.estimate, digits), "interval": span(o.ends, digits) if o.ends else "", "practically_equivalent": o.equivalent if judged else ""}
        for side, t in (("ahead", o.up), ("behind", o.down), ("below_delta", o.below), ("above_minus_delta", o.above)):
            row |= {f"p_{side}": share(t and t.p), f"p_{side}_own_errors": by_arm(t.own) if t else ""}
        row["difference_own_errors"] = by_arm(o.own_estimates, lambda x: num(x, digits))
        row["interval_own_errors"] = by_arm(o.own_ends, lambda e: span(e, digits))
    if isinstance(sens, str):  # 7.8: the decision that has the figures
        row |= dict.fromkeys(("detectable", "detectable_pairs", "equivalence_power"), "") | {"detectable_recorded_in": sens}
    elif sens:
        row |= {"detectable": "" if sens["mde"] is None else num(sens["mde"]), "detectable_pairs": sens["n"],
                "equivalence_power": "" if sens["power"] is None else f"{sens['power']:.3f}"}
    return row


def curve_row(x, o, how=MAIN):
    nominal = mark(o.nominal) and f"without shift: {mark(o.nominal)}"
    row = {"family": "H4", "against": x.data.b, "curve": x.key, "how": how.name, "alpha": f"{ALPHA['H4']:.7f}", "pairs": o.n,
           "mark": "; ".join(filter(None, (mark(o), "" if how.profit or o.gone else nominal))), "pairs_with_a_seed_missing_otherwise": missing_otherwise(x.data)}
    if o.n:
        row |= {"H4a": o.joint, "H4b": "" if not o.under else "supported" if o.supported else "not supported", "category": "" if not o.under else o.category}
        for scale, slope, f, r in zip(("own", "nominal"), o.slope, o.falls, o.rises, strict=False):
            row |= {f"slope_{scale}": num(slope, 4), f"p_falls_{scale}": share(f.p), f"p_falls_{scale}_own_errors": by_arm(f.own),
                    f"p_rises_{scale}": share(r.p), f"p_rises_{scale}_own_errors": by_arm(r.own)}
        row |= {f"outermost_{scale}": num(v) for scale, v in zip(("own", "nominal"), o.outer, strict=False)}
        for label, t in (*zip(("under_delta_own", "under_delta_nominal"), o.under, strict=False), ("above_zero", o.above), ("below_zero", o.below)):
            row |= {f"p_{label}": share(t and t.p), f"p_{label}_own_errors": by_arm(t.own) if t else ""}
        names = (("slope", 4),) if how.profit else (("slope_own", 4), ("slope_nominal", 4), ("outermost_own", 3), ("outermost_nominal", 3))
        for i, (what, digits) in enumerate(names):
            row[f"interval_{what}"] = span((*o.ends, *o.outer_ends)[i], digits) if o.ends else ""
            row[f"{what}_own_errors"] = by_arm({arm: v[i] for arm, v in o.own_estimates.items()}, lambda x, digits=digits: num(x, digits))
            row[f"interval_{what}_own_errors"] = by_arm({arm: v[i] for arm, v in o.own_ends.items()}, lambda e, digits=digits: span(e, digits))
        if o.under:
            row["crossings"] = "; ".join(factor(x.family, x.direction, s) for s in o.crossings) + (
                " (not established)" if o.category == "U" and o.crossings else "")  # 8.5
            row["category_on_the_nominal_scale"] = o.category0
    return row


def further_rows(name, o, how=MAIN):
    """Every further test that a removed file or a result still on file asks for, with its p-value, its estimate and its interval (7.1, 10.4)."""
    if isinstance(o, Outcome):
        tests = (("ahead", o.up, 0), ("behind", o.down, 0), ("below_delta", o.below, 0), ("above_minus_delta", o.above, 0))
    else:
        scales = ("own", "nominal")
        tests = (*((f"falls_{k}", t, i) for i, (k, t) in enumerate(zip(scales, o.falls, strict=False))),
                 *((f"rises_{k}", t, i) for i, (k, t) in enumerate(zip(scales, o.rises, strict=False))),
                 *((f"under_delta_{k}", t, 2 + i) for i, (k, t) in enumerate(zip(scales, o.under, strict=False))), ("above_zero", o.above, 2), ("below_zero", o.below, 2))
    out = []
    for test, t, i in tests:
        for way, p in t.more.items() if t else ():
            n, estimate, found = o.tries[way]
            if isinstance(o, CurveOutcome):
                estimate, found = estimate[i], found and found[i]
            with_ = [f"{arm}: removed files at its {which}{f' at level {j}' if isinstance(o, CurveOutcome) else ''}" for arm, j, which in way.files]
            with_ += [f"{arm}: own errors at its {LOW}" for arm in way.own] + (["results still on file"] if way.known else [])
            digits = 1 if how.scale == "raw" else 4 if test.startswith(("falls", "rises")) else 3
            out.append({"comparison": name, "how": how.name, "test": test, "with": "; ".join(with_), "pairs": n, "p": share(p), "alpha": f"{t.alpha:.7f}",
                        "rejects": p <= t.alpha, "estimate": num(estimate, digits), "interval": span(found, digits) if found else ""})
    return out


def point_rows(x):
    """8.4: each level's mean difference on both scales with its unadjusted 95% interval, and how the reference gap moves."""
    if not x.main.n:
        return []
    s = scored(x.data)
    gap = (x.data.oracle - x.data.naive)[s.ok]
    return [{"against": x.data.b, "curve": x.key, "level": j, "factor": factor(x.family, x.direction, size), "pairs": x.main.n,
             "own": num(over_pairs(s.own[:, j])), "own_95": span(ends(s.own[:, j], POINTS)),
             "nominal": num(over_pairs(s.nominal[:, j])), "nominal_95": span(ends(s.nominal[:, j], POINTS)),
             "mean_gap": num(gap[:, j].mean(), 1), "mean_ratio": num((gap[:, j] / gap[:, 0]).mean()), "largest_ratio": num((gap[:, j] / gap[:, 0]).max()),
             "ratio_of_sums": num(gap[:, j].sum() / gap[:, 0].sum())} for j, size in enumerate(x.data.x)]


def home(res, name):
    """The family that a comparison stands under. Without H2, its two comparisons are H4's condition 1."""
    return f"H{name[1]}" if f"H{name[1]}" in res.verdicts else "H4"


def is_judged(words):
    """Whether a family's verdict is one. The other kind says that the family is descriptive (section 1, 10.9)."""
    return not words.startswith("descriptive")


def outcome_rows(res):
    """The rows of the results table. The family's verdict comes first, so a result against the hypothesis is its first row."""
    return [row for family, words in res.verdicts.items() for row in (
        {"family": family, "comparison": "verdict", "result": words},
        *(study_row(family, n, s, s.main, sens=res.sens.get(n.removeprefix("C1 ")), judged=is_judged(words))
          for n, s in res.studies.items() if home(res, n) == family))]


def repaired_since(c, then):
    """{episode: decision}: those above their bound under the first closing note of which a decision has made the run, or hindsight's on that pair, stale
    since (10.6). They do not take the outcomes of that state away, which 10.3 and 4.5 have printed: there `above_bound` names them (D44)."""
    over, stale = {*held_to_the_bound(then)["above"]}, c.log.config["stale"]
    runs = {R.show(k): (r["run_id"], then.records["hindsight", *k[1:3], None]["run_id"]) for k, r in then.records.items() if R.show(k) in over}
    return {x: stale[run] for x, both in runs.items() for run in both if run in stale}


def before_the_repair(repaired, on=""):
    """What stands at the head of that copy, once for each decision, or a reader sees other figures and not why (event 3798). It gives no profit. on: where these
    episodes were above it, if not as a whole."""
    out = []
    for d in sorted({*repaired.values()}):
        over = sorted(x for x, by in repaired.items() if by == d)
        out.append(f"Before the repair under {d}: {episodes(len(over))} {'was' if len(over) == 1 else 'were'} above the hindsight bound{on} ({', '.join(over)}).")
    return out


def then_on_an_item(res, c, before):
    """The names of `above_bound_first_note` {episode: the decision on it}, which the copy alone reads (T3.7e, E47). Each has to have been above its bound there
    on an item alone: one above it as a whole needs no name (repaired_since), and `above_bound` covers both states. before: what under_first_note gave."""
    names = c.log.config.get("above_bound_first_note", {})
    then, at_the_time = before if isinstance(before, tuple) else (Results(), None)
    whole = held_to_the_bound(at_the_time)["above"] if at_the_time else ()
    if idle := sorted(names.keys() - then.above.difference(whole, c.log.config.get("above_bound", {}))):
        if at_the_time:  # a part of the copy that was refused is not in it, and left a row that the run itself does not have
            why = "; ".join(x["why"] for x in then.tables.get("waits", []) if x not in res.tables.get("waits", []))
        else:
            why = before or "no block that is read has a second closing note"
        raise R.Refused(f"`above_bound_first_note` names {', '.join(idle)}, and it is for episodes that were above their bound on an item alone at a first closing note and that "
                        f"`above_bound` does not name (T3.7e, E47)" + (f". For that note: {why}" if why else ""))
    return names


def under_first_note(c, res, more=()):
    """10.3: what the same run would have found at the first closing note of each block that has more than one, with the records checked as they stood
    then. None if no block that it reads has; in words if nothing was computed then."""
    try:
        if not (log := R.at_first_closing(c.log, tuple(c.closed))):
            return None
        then = R.check(log, tuple(c.closed))
        log.config["above_bound"] = repaired_since(c, then) | log.config.get("above_bound", {}) | log.config.get("above_bound_first_note", {})
        found = results(then, tuple(res.verdicts), res.sens)
        found.first = True
        for add in more:
            add(found, fallback(of_closed_blocks(then)))
        return found, then
    except R.Refused as e:
        return str(e)


def tables_of(res, c):
    """A run's tables, {name: rows}."""
    def hows(x):
        return [(h, o) for h, o in ((How("second seed"), x.second), *((h, x.reruns.get(h.name)) for h in RERUNS)) if o]

    def waits(*arms):
        return {"not_yet": words} if (words := not_yet(c, *arms)) else {}

    def noted_rows(rows):
        return [r | waits(r.get("first", ""), r.get("second", "")) for r in rows]
    curves = [x for found in res.curves.values() for x in found.values()]
    both = [(n, s) for n, s in res.studies.items()] + [(f"H4 {x.data.b} {x.key}", x) for x in curves]
    return dict(
        confirmatory=noted_rows(outcome_rows(res)),
        detectable_h1=h1_table(n) if "H1" in res.verdicts and (n := tested_step(c.log.config)) else [],
        late_raise=[{"raise": late["raise"], "step": late["step"], "pairs_played": c.log.config["p_llm"], "pairs_tested": late["pairs"], "kept_by_the_raise": ", ".join(
            [*late["kept"], *late["h3"]])}] if (late := c.log.config.get("late_raise")) else [],
        reruns=noted_rows(study_row(family, name, s, o, how, judged=is_judged(words)) for family, words in res.verdicts.items() for name, s in res.studies.items()
                     if home(res, name) == family for how, o in hows(s)) + [curve_row(x, o, how) for x in curves for how, o in hows(x)],
        curves=[curve_row(x, x.main) for x in curves],
        curve_points=[r for x in curves for r in point_rows(x)],
        curve_counts=[r for other, found in res.curves.items() for r in count_rows(other, found, c.log.config["held"])],
        further_tests=[r for n, x in both for how, o in ((MAIN, x.main), *hows(x)) for r in further_rows(n, o, how)],
        closing_notes=noted_rows([{"notes": label} | study_row(home(res, n), n, s, s.main, judged=is_judged(res.verdicts[home(res, n)]))
                                  for n, x in res.studies.items() for label, s in x.under.items()])
        + [{"notes": label, "comparison": f"H4 {s.data.b} {s.key}"} | curve_row(s, s.main) for x in curves for label, s in x.under.items()],
        closing_notes_without_outcome=res.stopped,
        early_runs=[{"episode": R.show(k), "run": run.id, "decision": run.early["decision"], "seen": run.early["seen"], "early_profit": num(r["profit"], 2),
                     "later_profit": num(c.records[k]["profit"], 2) if k in c.records else ""} | waits(k[0]) for k, r, run in c.early],
        pairs_left_out=[{"comparison": n, "analysis": h.name} | r for n, s in both for h in (MAIN, *RERUNS)
                        if h is MAIN or h.scale in ("NS_h", "share") for r in left_out(s.data, h)],
        pairs_with_fewer_seeds=[{"comparison": n} | r for n, s in both for r in s.fewer_seeds],
        training_seeds=[
            {"comparison": n, "what": what, **{str(k): num(t, 4 if "slope" in what else 3) for k, t in zip(R.PPO_SEEDS, v, strict=True)},
             "above_zero": int((v > 0).sum()) if what.startswith("T_k") else "",
             **({f"pairs_{k}": n for k, n in zip(R.PPO_SEEDS, s.seed_pairs()[what], strict=True)} if what.startswith("T_k") else {}), **waits(s.data.b)}
            for n, s in both if s.data.a == "ppo" and s.main.n for what, v in s.seed_values().items()],
        records_not_used=[r | waits(r["episode"]) for r in unused_records(fallback(of_closed_blocks(c)))], **res.tables)


NOT_AS_TYPED = re.compile(r"""[#$&^~\\{}`<>|"]|[^ -~]""")  # the harness escapes % and _ alone; TeX reads the others as commands, or prints another sign or none


def sentence_claims(said):
    """13.2: the fields of a sentence are filled from claims, so each sentence is one as a whole (D45). The key: its place, where it stands, its number there
    and how many stand there, so that one left out shows (event 3798)."""
    places = {}
    for x in said:
        places.setdefault(f"sentences.{x['place'].replace(' ', '.')}.{x['where']}", []).append(x["text"])
    return {f"{stem}.{i}.of.{len(texts)}": text for stem, texts in places.items() for i, text in enumerate(texts, 1)}


def write(res, c, inputs, out, constructed=False, more=()):
    """The run's files. more: the functions that added to res, for what they add under a first closing note. What can be refused is refused before the
    first file."""
    config = c.log.config
    held = set(config.get("sensitivity_runs", [])) if any(isinstance(r, dict) for r in res.sens.values()) else set()
    if held - set(inputs):
        raise R.Refused(f"{min(held - set(inputs))} holds 7.8's records, and it is not an input (7.1)")
    others = R.other_runs(c, res.used, set(inputs) - held)
    idle = sorted(config.get("above_bound", {}).keys() - res.above)
    if idle:
        raise R.Refused(f"`above_bound` names {', '.join(idle)}, and no episode there is above the bound (E26)")
    before = under_first_note(c, res, more)
    then, at_the_time = before if isinstance(before, tuple) else (Results(), None)
    on_an_item = then_on_an_item(res, c, before)
    confirmatory = {f for f, v in res.verdicts.items() if is_judged(v)}

    claims, late, sentences = {}, {}, res.sentences
    for family, words in res.verdicts.items():
        own = {name: s for name, s in res.studies.items() if home(res, name) == family}
        if waits := not_yet(c, *(arm for s in own.values() for arm in (s.data.a, s.data.b))):  # 12.9, row 67
            late[family] = waits
            sentences = [x | ({"not_yet": waits} if x["place"].split()[0] == family else {}) for x in sentences]
        else:
            claims |= {f"{family}.verdict": words, **sentence_claims(x for x in sentences if x["place"].split()[0] == family)}
        for name, s in own.items():
            if not_yet(c, s.data.a, s.data.b):
                continue
            claims |= {f"{name}.pairs": str(s.main.n)}
            if s.main.n:
                claims |= {f"{name}.difference": num(s.main.estimate), f"{name}.interval": span(s.main.ends), f"{name}.level": level(s.alpha),
                           f"{name}.p_ahead": share(s.main.up.p), f"{name}.p_behind": share(s.main.down.p)}
    for x in (x for found in res.curves.values() for x in found.values() if x.main.n):
        stem = f"H4.{x.data.b}.{x.key.replace(' ', '.')}"
        claims |= {f"{stem}.pairs": str(x.main.n), f"{stem}.category": x.main.category, f"{stem}.H4a": x.main.joint,
                   f"{stem}.H4b": "supported" if x.main.supported else "not supported"}
        claims |= {f"{stem}.slope_{s}": num(v, 4) for s, v in zip(("own", "nominal"), x.main.slope, strict=True)}
        claims |= {f"{stem}.interval_{s}": span(e, 4) for s, e in zip(("own", "nominal"), x.main.ends, strict=True)}

    tables = tables_of(res, c)
    if at_the_time:  # D27: every table of the run, not the confirmatory ones alone
        tables |= {"first_closing_note" if name == "confirmatory" else f"first_closing_note_{name}": rows for name, rows in tables_of(then, at_the_time).items()}
        repairs = [*before_the_repair(repaired_since(c, at_the_time)), *before_the_repair(on_an_item, " on an item alone")]
        tables["first_closing_note"][:0] = [{"family": ", ".join(res.verdicts), "comparison": "", "result": x} for x in repairs]
        tables["first_closing_note_runs"] = [{"run_id": r["run_id"], "arm": r["arm"], "now": r["why"]} for r in others if r["run_id"] in then.used - res.used]
    elif before:
        tables["first_closing_note"] = [{"family": ", ".join(res.verdicts), "comparison": "none", "result": before}]
    tables["other_official_runs"] = others

    made = [s for n, s in res.studies.items() if s.main.n and (f"H{n[1]}" in confirmatory or n[1] == "2")]
    tested = [x for x in res.curves.get("heuristic", {}).values() if x.main.n]  # H4a and H4b each
    files = {"sentences": sentences, "claims": dict(**claims, **res.claims),
             "checks": R.report(c, expected(c)) | {"held_to_the_bound": held_to_the_bound(c)},
             "result": {"metrics": {"comparisons_with_a_test": len(made) + 2 * len(tested), "tests_made": tests_made(made + tested)},
                        "planned": planned(len(config["h1"]), 0 if res.verdicts.keys() - confirmatory >= {"H3"} else len(config["h3"]), "H5" in confirmatory),
                        "verdicts": res.verdicts, **({"not_yet": late} if late else {}), "title": res.title, "last_event": c.log.last, "inputs": sorted(inputs)}}
    for name in ("groups", "blobs/closed"):  # D-0307: blobs/ holds what may not be public
        now, early = (getattr(x, Path(name).name) for x in (res, then))
        files |= {name: now | ({"first_closing_note": early} if early else {})} if now or early else {}

    tables, files, out = reworded(tables, config), reworded(files, config), Path(out)
    printed = [(f"the claim {without_its_number(key)}", text) for key, text in files["claims"].items()]  # a sentence that waits too: no word changes once it was read
    for what, text in printed + [(f"a sentence under {x['place']} ({x['where']})", x["text"]) for x in files["sentences"] if x.get("not_yet")]:
        if odd := NOT_AS_TYPED.search(text):
            raise R.Refused(f"{what} holds {odd[0]!r}, which TeX would not print as it stands (13.2, event 3798)")
    (out / "tables").mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        if rows:
            with open(marked(out / "tables" / f"{name}.csv", constructed), "w", newline="") as f:
                w = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)))
                w.writeheader()
                w.writerows(rows)
    for name, what in files.items():
        (out / name).parent.mkdir(exist_ok=True)
        marked(out / f"{name}.json", constructed).write_text(as_json(what))


def marked(file, constructed):
    """A constructed file says so by its name, so the harness finds no claim in it."""
    return file.with_name(f"constructed_{file.name}") if constructed else file


def count_rows(other, found, held):
    """8.6's counts over all family-directions that ran, without the held ones, and in 8.3's groups (D-0271)."""
    away = shifts(k for k in found if k in held)
    keys = {"all": tuple(found), **({f"without {join(away)}": [k for k in found if k not in held]} if away else {}), **GROUPS}
    return [{"against": other, "group": g} | tally([x for k, x in found.items() if k in own])
            | {"note": f"lead time up is {WORDS['d_L up']}" if g == "visible at day 0" and "d_L up" in found else ""} for g, own in keys.items()]


def as_json(what):
    return json.dumps(what, indent=1, default=lambda v: sorted(v, key=str) if isinstance(v, set) else str(v)) + "\n"


def unused_records(c):
    """7.1: a finished record that is not the one that counts, beside the one that is, with its run and status. Never a claim."""
    out = []
    for k, tried in c.attempts.items():
        if not_available(c, k[0]):
            continue
        anchors = [c.records.get((arm, k[1], k[2], None)) for arm in ("naive", "oracle")]
        for t in tried:
            if k in c.records and t["record"] and t["record"] is not c.records[k] and all(anchors):
                low, gap = anchors[0]["profit"], anchors[1]["profit"] - anchors[0]["profit"]
                ns = [num((r["profit"] - low) / gap) if gap > 0 else "undefined" for r in (t["record"], c.records[k])]
                out.append({"episode": R.show(k), "run_id": t["run"].id, "status": t["run"].status, "NS": ns[0], "NS_that_counts": ns[1]})
    return out


def expected(c):
    """The protocol's counts for the report (7.1). A family-direction that was cut has no levels."""
    config, (levels, seeds) = c.log.config, design(c.log) or ({}, None)
    return R.expected_counts({k: n for k, n in levels.items() if k not in config.get("cut", {})}, seeds, config.get("p_llm"))


def read_sensitivity(log, folder, constructed=False):
    """7.8's records, from the runs that the configuration names, each file as the ledger has it. A run that rests on one that is not official
    gives no claim (7.1, 13.2)."""
    out = {}
    for run in log.config.get("sensitivity_runs", []):
        file = Path(folder) / run / f"{'constructed_' if constructed else ''}sensitivity.json"
        filed = [e["data"]["files"].get(file.name, {}).get("sha") for e in log.of("run_end") if e["data"]["run_id"] == run and e["data"]["exit"] == 0]
        if not file.is_file() or filed != [R.sha(file)]:
            raise R.Refused(f"{file} is absent, or is not the file that the ledger has for {run}")
        for other in next(e["data"]["inputs"] for e in log.of("run_start") if e["data"]["run_id"] == run):
            if other not in log.runs:
                raise R.Refused(f"{run} holds 7.8's records and rests on {other}, which is no official run, so its figures are no claims (7.1, 13.2)")
        out |= R.evidence([json.loads(file.read_text())], file, constructed)[0]
    return out


# ------------------------------------------------------------------------------------------------- command line
def main(argv=None, constructed=False, more=()):
    """constructed: a test's own call on constructed files. What it writes is marked, so the harness finds no claim in it. more: the functions
    add(res, c) by which other modules put their part into the result of the same run (T3.7d, T3.7e)."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("mode", choices=("checks", "tests", "sensitivity"))
    p.add_argument("--ledger", required=True, type=Path)
    p.add_argument("--runs", required=True, type=Path)
    p.add_argument("--families", default="", help="for tests and sensitivity, such as H2,H1")
    p.add_argument("--blocks", default="", help="such as 1,3: what checks reads, or what tests reads beside the blocks of its families")
    a = p.parse_args(argv)
    env = {k: os.environ.get(f"HARNESS_{k}", "") for k in ("RUN_KIND", "RUN_DIR", "RUN_ID", "CONFIG", "INPUTS")}
    if env["RUN_KIND"] != "analysis":
        raise R.Refused("official records are read only by a run of kind analysis (10.3)")
    families, inputs = [f for f in a.families.split(",") if f], [i for i in env["INPUTS"].split(",") if i]
    asked = {int(b) for b in a.blocks.split(",") if b}
    if set(families) - READS.keys() or a.mode != "checks" and not families:
        p.error(f"--families takes one or more of {', '.join(READS)}")
    out, prefix, extra = Path(env["RUN_DIR"]), "constructed_" if constructed else "", {"constructed": True} if constructed else {}
    config = R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]
    if a.mode == "sensitivity":
        rows = R.dev_records(a.ledger, a.runs, inputs, constructed, config.get("stale"))
        out.joinpath(f"{prefix}sensitivity.json").write_text(as_json(sensitivity_records(rows, families, config) | extra))
        return
    log = R.load(a.ledger, a.runs, config, until=env["RUN_ID"], constructed=constructed)
    if a.mode == "checks":
        c = R.check(log, sorted(asked or log.lines))
        out.joinpath(f"{prefix}checks.json").write_text(as_json(R.report(c, expected(c)) | extra))
        print(f"{len(c.open)} open stops; " + "; ".join(f"block {b}: {why or 'closed'}" for b, why in c.closed.items()))
        return
    c = R.check(log, sorted({*blocks(families), *asked}))
    res = results(c, families, read_sensitivity(log, a.runs, constructed))
    for add in more:
        add(res, fallback(of_closed_blocks(c)))
    write(res, c, inputs, out, constructed, more)


def sensitivity_records(rows, families, config):
    out = {}
    if config.get("fallback"):  # 5.4: the bound is the normaliser, on dev worlds too
        bounds = {(r["world_id"], r["eval_seed"]): r["hindsight_bound"] for r in rows if r["arm"] == "hindsight"}
        keys = [(r["arm"], r["world_id"], r["eval_seed"], r["train_seed"]) for r in rows]
        stop_above([R.show(k) for k, r in zip(keys, rows, strict=True) if above(r["profit"], bounds.get(k[1:3], math.inf))], config)
        rows = [r for r in rows if r["arm"] != "oracle"] + [as_planner(r) for r in rows if r["arm"] == "hindsight"]
    if "H2" in families:
        for name, other in (("C2.1", "heuristic"), ("C2.2", "pto")):
            d, gone = dev_differences([r for r in rows if r["arm"] in ("naive", "oracle", "ppo", other)], other)
            if len(d) + len(gone) != 30:
                raise R.Refused(f"7.8 takes the 30 evaluator pairs, and the runs given hold {len(d) + len(gone)} for {name}")
            out[name] = sensitivity(d, "H2") | {"left_out": gone}
    if "H1" in families:
        for m in config["h1"]:
            d, gone = dev_differences([r for r in rows if r["arm"] in ("naive", "oracle", "ppo", m)], m)
            out[m] = sensitivity(d, "H1", tested_step(config)) | {"left_out": gone}
    return out


if __name__ == "__main__":
    # confirm is the module that the others import, and not this copy of it
    from analysis import confirm, describe, elasticity, products  # noqa: PLW0406
    try:
        # in this order: S10's split of S8 reads describe.py's table, and elasticity.py repeats that split by source
        confirm.main(more=(describe.add, products.add, elasticity.add))
    except R.Refused as e:
        sys.exit(f"refused: {e}")
