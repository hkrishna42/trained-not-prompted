"""A second implementation of the tests in analysis/confirm.py, in exact fractions and without numpy in its arithmetic. It was written from
the words of the amended protocol: 5.4, 7.1 (missing episodes, an arm's own errors), 7.2 with every sign vector, S5's reruns, 7.6 (which
rerun changes a classification, and what of it stands in the abstract), and the tests of 8.4 and 8.5. It plays random constructed cases
through both and compares every estimate, p-value and classification. From the repository root:

    UV_NO_EDITABLE=1 uv run --locked python -m analysis.tests.second_implementation 3000 1200         comparisons, curves
    UV_NO_EDITABLE=1 uv run --locked python -m analysis.tests.second_implementation 3000 800 coarse   ties and flat curves are common
    UV_NO_EDITABLE=1 uv run --locked python -m analysis.tests.second_implementation planted           does it notice a fault in confirm.py?

What it does not cover: drawn sign vectors (its cases have 3 to 8 pairs), intervals, 8.5's categories, the bootstrap, the words of the
sentences, and H4b's condition 1 near delta: that an estimate within 1e-12 of it counts as delta rests on worked cases alone (D1 of 12.6 in
docs/review_responses/T3.7b-expected.md). It has the same author as confirm.py, so a misreading of the protocol that is in both does not show."""
import importlib.util
import sys
import tempfile
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
from random import Random

import numpy as np

DELTA = F(1, 20)
ARMS = ("ppo", "heuristic")
ALPHA_H4 = 0.13  # 3 to 8 pairs never reject at H4's own alpha, and what follows a rejection is compared here too
WAYS = {"main": "mean", "NS_h": "mean", "raw": "mean", "share": "mean", "iqm": "iqm", "world": "mean", "zero": "mean", "lowest": "mean",
        "ten": "mean"}


def mean(v):
    return sum(v) / len(v)


def iqm(v):
    v, g = sorted(v), len(v) // 4
    return mean(v[g:len(v) - g])


STAT = {"mean": mean, "iqm": iqm}


@lru_cache(None)
def p(d, null, side, stat):
    """7.2: the share of sign vectors whose statistic is at least as far to the favoured side. side: +1 above null, -1 below."""
    e, stat = [x - null for x in d], STAT[stat]
    o = stat(e)
    hits = sum(side * (stat([s * x for s, x in zip(signs, e, strict=True)]) - o) >= 0 for signs in product((1, -1), repeat=len(e)))
    return F(hits, 2 ** len(e))


class Case:
    """profit[arm][pair][level][seed] is a fraction, None (lost), or "own" (lost to its own error). naive, oracle, bound: [pair][level]."""

    def __init__(self, rng, levels, coarse, one_arm=False):
        self.n, self.levels = rng.randint(6 if one_arm else 3, 8), levels
        self.worlds = [f"W{i * 2 // self.n}" for i in range(self.n)]

        def half(lo, hi):
            return F(rng.randint(2 * lo, 2 * hi), 2)
        self.naive = [[half(-10, 10) for _ in range(levels)] for _ in range(self.n)]
        self.oracle = [[self.naive[i][j] + (half(-5, 0) if rng.random() < 0.02 else half(40, 160)) for j in range(levels)] for i in range(self.n)]
        self.bound = [[self.oracle[i][j] + half(0, 60) for j in range(levels)] for i in range(self.n)]
        shift, spread = rng.choice([-20, -3, 0, 3, 20, 30]), rng.choice([2, 10, 30])
        tilt = rng.choice([-15, -8, 8, 15] if one_arm else [0, 0, -8, 8, -15])
        lossy = rng.random() < 0.8 and not one_arm
        if coarse:  # every value on a coarse grid
            step = rng.choice([F(5), F(10)])

            def half(lo, hi):
                return step * rng.choice([-1, 0, 0, 0, 1])
            self.naive = [[F(0)] * levels for _ in range(self.n)]
            size = rng.choice([[100] * levels, [100, 150, 300][:levels], [100, 70, 30][:levels]])
            self.oracle = [[F(size[j]) for j in range(levels)] for i in range(self.n)]
            self.bound = [[F(size[j] * 3, 2) for j in range(levels)] for i in range(self.n)]
            lossy, shift = rng.random() < 0.3 and not one_arm, rng.choice([0, 0, 5, 10])
        whole = rng.random() < 0.3  # sometimes a cell of ppo loses all its seeds at once

        def one(base):
            u = rng.random()
            return None if lossy and u < 0.04 else "own" if lossy and u < 0.10 else base + half(-spread, spread) - (half(40, 80) if rng.random() < 0.04 else 0)

        def cell(i, j):
            got = [one(self.naive[i][j] + 50 + shift + tilt * j) for _ in range(3)]
            return [rng.choice([None, "own"])] * 3 if lossy and whole and rng.random() < 0.08 else got
        self.profit = {"ppo": [[cell(i, j) for j in range(levels)] for i in range(self.n)],
                       "heuristic": [[[one(self.naive[i][j] + 50)] for j in range(levels)] for i in range(self.n)]}
        if one_arm:
            self.lose(rng, *((0, levels - 1) if tilt < 0 else (levels - 1, 0)))
        for table in (self.naive, self.oracle, self.bound):
            if rng.random() < 0.08:
                table[rng.randrange(self.n)][rng.randrange(levels)] = None
        self.memo = {}

    def lose(self, rng, high, low):
        """Losses of ppo alone, which the draws above hardly ever give a slope: all seeds at the level where its lead is low, on half the pairs,
        to a machine, and one seed where it is high to its own error. In a third of the cases the heuristic loses an episode too."""
        pairs = rng.sample(range(self.n), self.n)
        out, ppo = pairs[:self.n // 2], self.profit["ppo"]
        for i in out:
            ppo[i][low] = [None] * 3
        ppo[out[0]][high][0] -= rng.choice([20, 60, 120])  # its lowest result there, on a pair that is out
        ppo[pairs[-1]][high][0] = "own"
        if rng.random() < 1 / 3:
            self.profit["heuristic"][out[1]][low][0] = rng.choice([None, "own"])

    def data(self, A):
        """The case as confirm.py takes it."""
        def num(v):
            return np.nan if v in (None, "own") else float(v)

        def arr(t):
            return np.array([[num(v) for v in row] for row in t])
        prof = {a: np.array([[[num(v) for v in cell] for cell in row] for row in t]) for a, t in self.profit.items()}
        cause = {a: np.array([[["machine-lost" if v is None else "programming-error" if v == "own" else "" for v in cell] for cell in row] for row in t], object)
                 for a, t in self.profit.items()}
        count, pairs = Counter(), []
        for w in self.worlds:
            pairs.append((w, count[w]))
            count[w] += 1
        return A.Data(*ARMS, pairs, prof, cause, arr(self.naive), arr(self.oracle), arr(self.bound), np.arange(self.levels, dtype=float), {})

    def gap(self, i, j, top="oracle"):
        t = {"oracle": self.oracle, "bound": self.bound}[top]
        return None if t[i][j] is None or self.naive[i][j] is None else t[i][j] - self.naive[i][j]

    def lowest(self, arm, j):
        """7.1: the lowest NS of any completed episode of the arm on the planned pairs at that level, over all its training seeds."""
        got = [(v - self.naive[i][j]) / self.gap(i, j) for i in range(self.n) if (self.gap(i, j) or 0) > 0
               for v in self.profit[arm][i][j] if v not in (None, "own")]
        return min(got) if got else None

    def cells(self, how, cond, only):
        """Every episode's profit after filling in, or None: 7.1's condition for the arms in cond, then S5's filling, or of that the own
        errors of the arm `only` alone."""
        out = {}
        for arm, t in self.profit.items():
            out[arm] = [[[] for _ in range(self.levels)] for _ in range(self.n)]
            for i in range(self.n):
                for j in range(self.levels):
                    g = self.gap(i, j)
                    for v in t[i][j]:
                        ns = None
                        if v == "own" and arm in cond:
                            ns = self.lowest(arm, j)
                        elif v in (None, "own") and how in ("zero", "lowest") and (only is None or v == "own" and arm == only):
                            ns = F(0) if how == "zero" else self.lowest(arm, j)
                        out[arm][i][j].append(v if v not in (None, "own") else None if ns is None or g is None else self.naive[i][j] + ns * g)
        return out

    def score(self, how, cond=(), only=None):
        """The pairs in the analysis and their differences on the level's own scale, and on the nominal one."""
        key = how, tuple(cond), only
        if key in self.memo:
            return self.memo[key]
        good = []
        for i in range(self.n):
            fine = all((self.gap(i, j) or 0) > 0 for j in range(self.levels))
            if how == "NS_h":
                fine = fine and all((self.gap(i, j, "bound") or 0) > 0 for j in range(self.levels))
            if how == "share":
                fine = fine and self.oracle[i][0] > 0
            if fine:
                good.append(i)
        cells = self.cells(how, cond, only)

        def member(i):
            for arm in ARMS:
                for j in range(self.levels):
                    there = [v is not None for v in cells[arm][i][j]]
                    if not (all(there) if how == "ten" and arm == "ppo" else any(there)):
                        return False
            return True
        used = [i for i in good if member(i)]

        def anchors(i, j):
            if how == "world":
                same = [k for k in used if self.worlds[k] == self.worlds[i]]
                return mean([self.naive[k][j] for k in same]), mean([self.oracle[k][j] for k in same])
            return self.naive[i][j], (self.bound if how == "NS_h" else self.oracle)[i][j]

        def ns(i, j, v):
            if how == "raw":
                return v
            if how == "share":
                return v / self.oracle[i][0]
            lo, hi = anchors(i, j)
            return (v - lo) / (hi - lo)

        def pair(arm, i, j):
            return mean([ns(i, j, v) for v in cells[arm][i][j] if v is not None])

        def width(i, j):
            lo, hi = anchors(i, j)
            return hi - lo
        d = [[pair("ppo", i, j) - pair("heuristic", i, j) for j in range(self.levels)] for i in used]
        size = [[width(i, j) for j in range(self.levels)] for i in used]
        self.memo[key] = used, d, [[x * s / g[0] for x, s in zip(row, g, strict=True)] for row, g in zip(d, size, strict=True)]
        return self.memo[key]

    def lost(self, how, arm, only=None):
        """The own errors of an arm on the pairs of the second test."""
        used = self.score(how, (arm,), only)[0]
        return sum(v == "own" for i in used for cell in self.profit[arm][i] for v in cell)

    def test(self, how, value, null, side, favours, stat, only=None):
        """(first p, {arm: second p} for each arm that the test favours and that has own errors there)."""
        first = p(tuple(value(self.score(how, (), only))), null, side, stat)
        return first, {arm: p(tuple(value(self.score(how, (arm,), only))), null, side, stat) for arm in favours if self.lost(how, arm, only)}


def same(t, want):
    """confirm.py leaves a second test out where the rerun itself puts the episodes at the lowest NS: there it is the first test."""
    first, second = want
    if abs(t.p - float(first)) > 1e-12 or t.own.keys() - second.keys():
        return False
    return all(abs(t.own.get(arm, t.p) - float(q)) < 1e-12 for arm, q in second.items())


def yes(want, alpha):
    first, second = want
    return first <= alpha and all(q <= alpha for q in second.values())


def least(n, stat):
    """7.2: the smallest p-value that n pairs can give."""
    return F(2 ** (n // 4), 2 ** n) if stat == "iqm" else F(1, 2 ** n)


def one_level(A, rng, coarse, seen):
    c, alpha = Case(rng, 1, coarse), rng.choice([0.0125, 0.05, 0.13, 0.25])
    s, tests = A.compare(c.data(A), alpha), 0
    if not c.score("main")[0]:
        assert s.main.n == 0 and set(s.reruns) <= {"raw, all pairs"}
        return 0

    def classify(name, stat, only=None):
        used, d, _ = c.score(name, (), only)
        if not used:
            return None

        def col(x):
            return [row[0] for row in x[1]]
        t = {"up": (F(0), 1, "ppo"), "down": (F(0), -1, "heuristic"), "below": (DELTA, -1, "heuristic"), "above": (-DELTA, 1, "ppo")}
        got = {f: c.test(name, col, null, side, (fav,), stat, only) for f, (null, side, fav) in t.items()}
        lead = "ahead" if yes(got["up"], alpha) else "behind" if yes(got["down"], alpha) else "neither"
        return got, lead, yes(got["below"], alpha) and yes(got["above"], alpha), float(STAT[stat](col((used, d)))), len(used)
    main = classify("main", "mean")
    changes = {x.how.name: x for x in s.changes}
    for name, stat in WAYS.items():
        o, mine = s.main if name == "main" else s.reruns.get(name), classify(name, stat)
        if o is None:  # left out only where nothing is missing
            assert name in ("zero", "lowest", "ten") and mine[1:] == main[1:], name
            continue
        assert o.n == (mine[4] if mine else 0), (name, o.n)
        if not mine:
            assert name not in changes
            continue
        got, lead, equal, estimate, n = mine
        assert abs(o.estimate - estimate) < 1e-9
        profit = name in ("raw", "share")
        for f in ("up", "down") if profit else got:
            assert same(getattr(o, f), got[f]), (name, f, getattr(o, f), got[f])
            tests += 1
        assert o.lead == lead and (profit or o.equivalent == equal), (name, o.lead, lead)
        if name == "main":
            continue
        # 7.6: is it named, which yes falls, and what of it stands in the abstract
        moved, turned = lead != main[1], not profit and equal != main[2]
        assert (name in changes) == ((moved or turned) and least(n, stat) <= alpha), (name, "named", alpha)
        if name in changes:
            x, fills = changes[name], name in ("zero", "lowest")
            falls = (moved and main[1] != "neither") + (turned and main[2])
            against = {"ahead": "heuristic", "behind": "ppo"}.get(lead)
            alone = classify(name, stat, against) if fills and moved and against else None
            lead_stays = fills and moved and against and not (alone and alone[1] == lead)  # it stands in the text alone
            stays = bool(lead_stays or fills and turned and equal)
            assert len(x.fallen) == falls and x.held == stays, (name, x, falls, stays)
            gains = fills and (moved and against or turned and equal)
            count = sum(v in (None, "own") for i in c.score(name)[0] for arm in ARMS for cell in c.profit[arm][i] for v in cell)
            assert sum(k for _, k in x.filled) == (count if gains else 0), (name, x.filled, count)
            named = falls or moved and not lead_stays or turned and not (fills and equal)
            text = s.flags(abstract=True)
            assert any(x.how.words in y for y in text) == bool(named), (name, "abstract", text)
            assert any(x.how.words in y and "no longer established" in y for y in text) == bool(stays and falls), (name, "short form", text)
            assert any(x.how.words in y for y in s.flags()), (name, "in full")
            seen["reruns that change a comparison"] += 1
            seen["with a yes that the abstract does not have"] += stays
    made = [t for o in (s.main, *s.reruns.values()) for t in (o.up, o.down, o.below, o.above) if t]
    seen["second p-values"] += sum(len(t.own) for t in made)
    seen["claims taken back by them"] += sum(bool(t.withdrawn) for t in made)
    return tests


def a_curve(A, rng, coarse, seen, nominal, one_arm=False):
    c, alpha = Case(rng, 3, coarse, one_arm), A.ALPHA["H4"]
    x, tests = A.curve(c.data(A), nominal, "s_D", "up"), 0
    if not c.score("main")[0]:
        assert x.main.n == 0 and not x.reruns
        return 0

    def slope(which):  # least squares on 0, 1, 2
        return lambda sc: [(row[2] - row[0]) / 2 for row in sc[which]]

    def last(which):
        return lambda sc: [row[2] for row in sc[which]]

    def classify(name, stat, only=None, barred=()):
        if not c.score(name, (), only)[0]:
            return None
        scales = (1,) if name in ("raw", "share") else (1, 2)
        t = {("falls", w): c.test(name, slope(w), F(0), -1, ARMS, stat, only) for w in scales}
        t |= {("rises", w): c.test(name, slope(w), F(0), 1, ARMS, stat, only) for w in scales}
        if len(scales) == 2:
            t |= {("under", w): c.test(name, last(w), DELTA, -1, ("heuristic",), stat, only) for w in scales}
            t |= {("above", 1): c.test(name, last(1), F(0), 1, ("ppo",), stat, only), ("below", 1): c.test(name, last(1), F(0), -1, ("heuristic",), stat, only)}
        ok = {k: yes(v, alpha) and k not in barred for k, v in t.items()}
        way = tuple("declined" if ok["falls", w] else "rose" if ok["rises", w] else "none" for w in scales)
        return t, way, len(scales) == 2 and all(ok[k, w] for k in ("falls", "under") for w in scales)
    main = classify("main", "mean")
    gone = [k for k, v in main[0].items() if k[0] in ("falls", "rises") and v[0] <= alpha and not yes(v, alpha)]
    changes = {y.how.name: y for y in x.changes}
    seen["slopes taken back"] += len(gone)
    for name, stat in WAYS.items():
        o = x.main if name == "main" else x.reruns.get(name)
        if o is None:
            continue
        used = c.score(name)[0]
        assert o.n == len(used), (name, o.n, len(used))
        if not used:
            continue
        # 7.6: a lost slope stays lost where the rerun fills in episodes of both arms, whose losses can cancel (events 3010 and 3011)
        fills = [arm for arm in ARMS if name in ("zero", "lowest") and any(v in (None, "own") for i in used for cell in c.profit[arm][i] for v in cell)]
        t, way, h4b = classify(name, stat, barred=gone if len(fills) == 2 else ())
        seen["slopes that one arm's episodes give back"] += len(fills) == 1 and any(yes(t[k], alpha) for k in gone)
        for (f, w), want in t.items():
            mine = getattr(o, f)
            mine = mine[w - 1] if isinstance(mine, tuple) else mine
            assert same(mine, want), (name, f, w, mine, want)
            tests += 1
        assert o.changes == way and (len(way) == 1 or o.supported == h4b), (name, o.changes, way)
        if name in ("main", "raw", "share") or least(len(used), stat) > alpha:
            continue
        # 7.6 for a slope: a new yes from filled-in episodes is tried for each of the two arms, and one of them is enough
        if name in ("zero", "lowest") and any(b not in ("none", a) for a, b in zip(main[1], way, strict=True)):
            alone = [classify(name, stat, only=arm) for arm in ARMS]
            allowed = any(z and all(b in ("none", y) for b, y in zip(way, z[1], strict=True)) for z in alone)
            h4b_new = h4b and not main[2]
            h4b_ok = h4b_new and any(z and z[2] for z in alone)
            assert changes[name].held == bool(not allowed or h4b_new and not h4b_ok), (name, way, allowed, h4b_new, h4b_ok)
            seen["new slopes by filling in"] += 1
            seen["of them in the abstract"] += allowed
        assert (name in changes) == (way != main[1] or h4b != main[2] or o.last != x.main.last), name
    return tests


def run(A, comparisons, curves, coarse=False):
    """(how many tests were compared, the cases that differ, how often the rarer rules were met). A: confirm.py, or a copy with a fault."""
    ones, seen, tests, differs = np.full((12, 1, 1), 60.0), Counter(), 0, []
    nominal = A.compare(A.Data(*ARMS, [("W0", i) for i in range(12)], {"ppo": ones + np.arange(12.0)[:, None, None], "heuristic": ones - 10},
                               {k: np.full((12, 1, 1), "", object) for k in ARMS}, np.zeros((12, 1)), np.full((12, 1), 100.0),
                               np.full((12, 1), 150.0), np.zeros(1), {}), 0.0125)  # ahead by 0.10 to 0.21, so H4b's condition 1 holds
    own, A.ALPHA["H4"] = A.ALPHA["H4"], ALPHA_H4
    try:
        for kind, f, cases, more in (("comparisons", one_level, comparisons, ()), ("curves", a_curve, curves, (nominal,)),
                                     ("one arm's losses", a_curve, curves // 4, (nominal, True))):
            for i in range(cases):
                try:
                    tests += f(A, Random(f"{kind} {i}"), coarse, seen, *more)
                except (AssertionError, ArithmeticError, AttributeError, LookupError, TypeError, ValueError) as e:  # a planted fault may crash it
                    differs.append((kind, i, repr(e)[:900]))
    finally:
        A.ALPHA["H4"] = own
    return tests, differs, dict(seen)


FAULTS = {  # what is wrong: (the words of confirm.py, what replaces them)
    "the lowest NS over the pairs that are defined at every level": (
        "~np.isnan(p) & (gap > 0)[..., None]", "~np.isnan(p) & (gap > 0).all(1)[:, None, None]"),
    "the lowest NS over all levels": (".min((0, 2))", ".min() * np.ones(p.shape[1])"),
    "the lowest NS left at 0": ('np.where(how.fill == "lowest", low[arm][:, None], 0.0)', "0.0"),
    "world anchors over all pairs of the world": (
        "naive[ok & (worlds == w)].mean(0), top[ok & (worlds == w)].mean(0)", "np.nanmean(naive[worlds == w], 0), np.nanmean(top[worlds == w], 0)"),
    "both arms' own errors filled in at once": ("s = scored(data, how, (arm,))", "s = scored(data, how, tuple(data.profit))"),
    "no condition for own errors in the reruns": ("if not how.beside and data.own[arm].any()", "if how is MAIN and data.own[arm].any()"),
    "every lost episode taken for an own error": ("{arm: cause == OWN for", "{arm: cause != '' for"),
    "a slope that was taken back comes back": ("and not s.fails and not s.barred", "and not s.fails"),
    "a slope favours one arm only": ("test(slope(s), side, 0.0, data.a, data.b)", "test(slope(s), side, 0.0, data.b if side else data.a)"),
    "a yes by filling in tried for the wrong arm": ("against = self.data.b if lead", "against = self.data.a if lead"),
    "a slope by filling in tried for one arm only": (
        "[self.alone(h, arm) for arm in self.data.profit]", "[self.alone(h, arm) for arm in (self.data.a,)]"),
    "practical equivalence by filling in stands in the abstract": ("alike = bool(h.fill) and equal and o.equivalent", "alike = False"),
    "a rerun that could not have rejected is named": ("if not o.able or not self.differs(o, h.profit):", "if not self.differs(o, h.profit):"),
    "the nominal scale divided the wrong way": ("d * (over / over[:, :1])[ok]", "d * (over[:, :1] / over)[ok]"),
    "a slope without its intercept": ("w = x - x.mean()", "w = x + 0.0"),
    "ties broken strictly": ("for x in (excess >= -tie, excess <= tie)", "for x in (excess > tie, excess < -tie)"),
    "a gap of 0 or less kept beyond the first level": ("return ok.all(1)", "return ok[:, 0]"),
    "a lost slope barred whichever arm lost episodes": ("barred=gone if fills_both(data, h) else ()", "barred=gone if h.fill else ()"),
}


def planted(A, comparisons=500, curves=150):
    """Each fault in turn, and how many cases notice it."""
    source = Path(A.__file__).read_text()
    for name, (old, new) in FAULTS.items():
        if source.count(old) != 1:
            raise SystemExit(f"{name}: confirm.py has changed there, and the fault has to be planted anew")
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "faulty.py"
            file.write_text(source.replace(old, new))
            spec = importlib.util.spec_from_file_location("faulty", file)
            faulty = sys.modules["faulty"] = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(faulty)
            yield name, len(run(faulty, comparisons, curves)[1])


def main(argv):
    """The exit code: 1 if a case differs, or if a planted fault goes unnoticed, and 0 otherwise."""
    from analysis import confirm
    if argv == ["planted"]:
        unnoticed = 0
        for fault, cases in planted(confirm):
            print(f"{fault}: {cases or 'NO'} cases differ", flush=True)
            unnoticed += not cases
        return int(unnoticed > 0)
    compared, wrong, met = run(confirm, int(argv[0]), int(argv[1]), "coarse" in argv)
    print("\n".join(map(str, wrong[:8])) + f"\n{compared} tests compared, {len(wrong)} cases differ\n{met}")
    return int(bool(wrong))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
