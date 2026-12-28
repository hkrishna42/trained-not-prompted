"""For the tests of analysis/realism: simulated records and sides, and a slow second implementation of the comparisons, written
from docs/review_responses/T2.10a-definitions.md. It works every item-store day out by itself, with scipy's negative binomial,
adds the days of a list of price weeks one by one, and shares no code with analysis/realism/compare.py. Then a finished run of
T2.4's program on simulated sales, a folder of worlds made from it, and a count of section 4 with verdicts that a test
chooses. Every value here is simulated or chosen; nothing is data.
"""
import json
import math
import sys
import tempfile
from functools import cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.optimize import brentq
from scipy.stats import nbinom, norm, t

from analysis import realism
from analysis.calibration import fit, m5, model, rules, simulate
from analysis.realism import compare, rates, report, sides
from storegym import world as storegym_world

sys.path += [str(Path(__file__).resolve().parents[2] / folder) for folder in ("tests/calibration", "scripts/ops")]
import itemcheck  # D-0307's check before a push  # noqa: F401
import runkit  # T2.4a's own kit, which writes a world as fit.py's docstring says

WINDOW = 180


def made(seed=1, items=10, stores=2, days=420, zero_share=0.0, level=(-0.8, 1.2), k=(0.6, 4.0), moves=0.25, beta=(2.5, 4.0), quiet=0.0):
    """(record, side). The sales are drawn from the side, so the side is right. `moves` is the share of price weeks off the
    reference price, `quiet` the share of the series with a stockout of 40 days in the window."""
    rng = np.random.default_rng(seed)
    n, week = items * stores, np.arange(days) // 7
    price = np.where(rng.random((n, week[-1] + 1)) < moves, rng.choice([0.8, 0.9, 1.1], (n, week[-1] + 1)), 1.0)
    side = compare.Side(
        log_mean=np.linspace(*level, n)[:, None] + 0.3 * np.sin(np.arange(days) * 2 * math.pi / 7) + rng.normal(0, 0.05, (n, 1)),
        q=np.log(price)[:, week], b=np.repeat(rng.uniform(*beta, items), stores)[:, None], cap=8.0, k=rng.uniform(*k, (n, 1)),
        pi=np.full((n, 1), zero_share), inside=np.ones((n, days), bool))
    lam = np.exp(side.log_mean + np.minimum(math.log(8), -side.b * side.q))
    y = np.where(rng.random((n, days)) < zero_share, 0, nbinom.rvs(side.k, side.k / (side.k + lam), size=(n, days), random_state=rng))
    for j in np.flatnonzero(rng.random(n) < quiet):
        y[j, -90:-50] = 0
    return record(y, np.ones((n, days), bool), np.repeat(np.arange(items), stores)), side


def record(y, listed, item, first_weekday=5, event=None):
    """The record of these sales. Price weeks start on the first day of the data, whose weekday is `first_weekday`."""
    days = y.shape[1]
    fitted = np.arange(days) < days - WINDOW
    mu, week = rules.mean_listed(y, listed & fitted), np.arange(days)[-WINDOW:] // 7
    return compare.Record(y=y, listed=listed, suspect=rules.suspect_days(y, listed, mu), run=compare.run_length(mu), item=np.asarray(item), week=week - week[0],
                          weekday=(np.arange(days)[-WINDOW:] + first_weekday) % 7, event=np.zeros(WINDOW, bool) if event is None else event)


# ---------------------------------------------------------------- the second implementation
def in_long_runs(zero, run):
    """P(day t stands in a run of at least `run` days without a sale): over the length a of the run that ends on t, times
    the probability that at least run - a more days without a sale follow."""
    n = len(zero)
    if not run:
        return np.zeros(n)
    ending = np.zeros((n, n + 1))  # P(exactly a such days end on t)
    for s in range(n):
        ending[s, 1:] = zero[s] * ending[s - 1, :-1] if s else [zero[0]] + [0] * (n - 1)
        ending[s, 0] = 1 - zero[s]
    follow = lambda s, b: math.prod(zero[s + 1:s + 1 + b]) if s + b < n else 0.0
    return np.array([sum(ending[s, a] * follow(s, max(0, run - a)) for a in range(1, s + 2) if ending[s, a] > 0) for s in range(n)])


class Slow:
    """The differences over a list of price weeks, in which a week counts as often as it stands there."""

    def __init__(self, r, s, top):
        self.r, days = r, s.log_mean.shape[1]
        lift = np.minimum(math.log(s.cap), -s.b * s.q)
        lam = np.exp(s.log_mean + lift)
        k, pi = np.broadcast_to(s.k, lam.shape), np.broadcast_to(s.pi, lam.shape)
        p = k / (k + lam)
        zero = pi + (1 - pi) * nbinom.pmf(0, k, p)
        long = np.array([in_long_runs(z, run) for z, run in zip(zero * r.listed[:, -days:], r.run, strict=True)])
        cut = lambda a: a[:, -WINDOW:]
        self.zero, self.long, self.lift, self.at_reference, self.units = map(cut, (zero, long, lift, (1 - pi) * np.exp(s.log_mean), (1 - pi) * lam))
        self.y, self.out, self.on = cut(r.y), cut(r.suspect), cut(r.listed) & cut(s.inside)
        k, p, pi = map(cut, (k, p, pi))
        self.up = np.stack([(1 - pi) * (nbinom.cdf(x, k, p) - nbinom.cdf(0, k, p)) for x in range(1, top + 1)], axis=2)
        self.c, self.above = np.zeros(p.shape), np.zeros(p.shape)
        for at in np.ndindex(p.shape):
            while pi[at] + (1 - pi[at]) * nbinom.cdf(self.c[at], k[at], p[at]) < 0.95:
                self.c[at] += 1
            self.above[at] = (1 - pi[at]) * nbinom.sf(self.c[at], k[at], p[at])

    def cells(self, mine, weeks, without_events=False):
        """The item-stores and the days of the scored days, those of a repeated week repeated."""
        found = [(j, d) for w in weeks for d in np.flatnonzero(self.r.week == w) for j in mine if self.on[j, d] and not (without_events and self.r.event[d])]
        return tuple(np.array(found).T)

    def daily_sales(self, mine, weeks):
        at = self.cells(mine, weeks)
        y = self.y[at]
        recorded = np.array([((0 < y) & (y <= x)).sum() for x in range(1, self.up.shape[2] + 1)])
        return self.up[at].sum(axis=0) / (1 - self.zero[at]).sum() - recorded / (y > 0).sum()

    def zero_after_the_rule(self, mine, weeks):
        at = self.cells(mine, weeks)
        kept = ~self.out[at]
        return np.array([(self.zero[at] - self.long[at]).sum() / (1 - self.long[at]).sum() - (kept & (self.y[at] == 0)).sum() / kept.sum()])

    def zero_over_all_days(self, mine, weeks):
        at = self.cells(mine, weeks)
        return np.array([self.zero[at].mean() - (self.y[at] == 0).mean()])

    def weekdays(self, mine, weeks):
        recorded, simulated = np.zeros(7), np.zeros(7)
        j, d = self.cells(mine, weeks, without_events=True)
        for day in range(7):
            at = j[self.r.weekday[d] == day], d[self.r.weekday[d] == day]
            recorded[day] = self.y[at].sum() / (~self.out[at]).sum()
            simulated[day] = self.units[at].sum() / (1 - self.long[at]).sum()
        return simulated / simulated.mean() - recorded / recorded.mean()

    def high_shares(self, mine, weeks):
        at = self.cells(mine, weeks)
        return self.above[at].sum() / (1 - self.long[at]).sum(), (self.y[at] > self.c[at]).sum() / (~self.out[at]).sum()

    def high_days(self, mine, weeks):
        simulated, recorded = self.high_shares(mine, weeks)
        return np.array([simulated - recorded])

    def price_factor(self, mine, weeks, times=None):
        """f of the Poisson fit with a free level for each item-store. `times` is how often each item-store counts."""
        rows = []
        for j in mine:
            by_week = []
            for w in weeks:
                d = np.flatnonzero((self.r.week == w) & self.on[j] & ~self.out[j])
                if len(d):
                    by_week.append((self.y[j, d].sum(), self.at_reference[j, d].sum(), self.lift[j, d[0]]))
            if by_week:
                rows.append((*np.array(by_week, dtype=float).T, 1 if times is None else times[j]))

        def score(f):
            e = [m * np.exp(f * v) for _, m, v, _ in rows]
            return sum(n * ((y * v).sum() - y.sum() * (x * v).sum() / x.sum()) for x, (y, _, v, n) in zip(e, rows, strict=True))
        return brentq(score, -60, 60, xtol=1e-12) if score(-60) > 0 > score(60) else math.inf


def factor_of(n):
    """Section 1.5: what the 95% point of the distances is multiplied by, for n units."""
    return math.sqrt(n / (n - 1)) * t.ppf(0.975, n - 1) / norm.ppf(0.975)


def point_95(distances):
    """The smallest of the distances that at least 95% of them stay within."""
    return next(x for x in sorted(distances) if sum(d <= x for d in distances) >= 0.95 * len(distances))


def verdict_of(differences, margin, own, limit):
    """Section 1.6 for several differences, by its words. margin: the one that covers all of them; own: one for each."""
    largest = max(differences, key=abs)
    if abs(largest) > limit and not largest - margin <= 0 <= largest + margin:
        return "unlike"
    return "within the limit" if all(-limit < d - m and d + m < limit for d, m in zip(differences, own, strict=True)) else "not settled"


# ---------------------------------------------------------------- a finished run of T2.4, and worlds
LAST_FIT, LAST_DEV = 472, 652  # protocol 3.3 at T = 1,040, by hand


class Finished:
    """What T2.4's program left behind on a simulated set, with the names that runkit.world asks for. Five items in each volume
    group and at least eight in each department, at six train-and-dev stores. Two specifications stand for the 24, since
    nothing here asks how one is chosen. "?" stands in the files wherever the report may not look: code that converts one
    fails. The file of the test stores is gone, so opening it fails too."""

    def __init__(self, base):
        s = {**simulate.load_set("recovery-nb"), "seed": 20279901, "days": 1040, "calendar_days": 1068, "late_items": 0, "promotion_rate": [0.1, 0.2],
             "items": {"FOODS_1": 9, "FOODS_2": 8, "FOODS_3": 8, "OTHER_1": 1}, "stockout_share": 0.3, "stockout_runs": 1, "stockout_length": 2.0}
        self.folder, self.out = base / "files", base / "R-20261228-000000-00f17e"
        self.note = simulate.generate("for the realism report's tests", s, self.folder)
        self.files = m5.Files(self.folder, simulated=True)
        self.split, self.stores = m5.split_stores(self.files.states), m5.split_stores(self.files.states)["train_dev"]
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(model, "candidates", lambda: [model.Spec(True, 0, "event_name", 0), model.Spec(**s["spec"])])
            fit.run(self.folder, runkit.OPERATING, self.out, simulated=True, jobs=1)
        (self.out / "blobs" / "test_store_parameters.json").unlink()
        self.blank()
        self.result, self.parameters = (json.loads((self.out / name).read_text()) for name in ("result.json", "blobs/parameters.json"))
        self.fitted, self.week = self.parameters["fitted"], self.files.calendar.week
        self.skus, self.items = self.fitted["skus"], [x["item"] for x in self.fitted["skus"]]

    def blank(self):
        weeks = self.files.calendar.weeks[:self.files.calendar.week[LAST_DEV - 1] + 1]
        for name, store_at, may_see in ((m5.SALES, 4, lambda cells: 6 + LAST_DEV), (m5.PRICES, 0, lambda cells: 4 if cells[2] in weeks else 3)):
            head, *lines = (self.folder / name).read_text().splitlines()
            rows = [line.split(",") for line in lines]
            keep = [may_see(c) if c[store_at] in self.stores else 6 if name == m5.SALES else 3 for c in rows]
            (self.folder / name).write_text("\n".join([head, *(",".join(c[:n] + ["?"] * len(c[n:])) for c, n in zip(rows, keep, strict=True))]) + "\n")
        result = json.loads((self.out / "result.json").read_text())
        result["inputs"]["sha256"] |= {name: fit.sha256(self.folder / name) for name in (m5.SALES, m5.PRICES)}
        (self.out / "result.json").write_text(json.dumps(result))


@cache
def finished():
    """Made once for all tests, which leave it as it is."""
    folder = tempfile.TemporaryDirectory()
    made = Finished(Path(folder.name))
    made.kept = folder  # deleted with the object, when Python ends
    return made


def write_worlds(folder, worlds: dict, parameters) -> Path:
    """A set of worlds as scripts/worlds.py writes one, as far as the report reads it: open/dev/ and index.json. worlds: {store:
    world}. There is no sealed/ to be opened."""
    entries = []
    (folder / "open" / "dev").mkdir(parents=True)
    for store, w in worlds.items():
        name = f"{store}-{LAST_FIT + 1}-1"
        path = folder / "open" / "dev" / f"{name}.json"
        path.write_text(json.dumps({**w, "world_id": name}) + "\n")
        entries.append({"path": f"open/dev/{name}.json", "world_id": name, "family": w["family"], "store": store, "first_day": LAST_FIT + 1, "draw": 1, "sha256": fit.sha256(path)})
    others = [{"path": f"{top}/{x}.json", "world_id": x, "family": family, "store": store, "first_day": first, "draw": 1, "sha256": "not looked at"}
              for top, family, store, first in (("open/train", "train", next(iter(worlds)), 265), ("sealed/test", "test", "SIM_CA_2", 681)) for x in [f"{store}-{first}-1"]]
    (folder / "index.json").write_text(json.dumps({"data_origin": "simulated", "inputs": {"params": fit.sha256(parameters)}, "worlds": [*others, *entries]}))
    return folder


# ---------------------------------------------------------------- a finished count
def made_up(kind, simulator, fault, comparison, row, n):
    """The verdict of set n of a kind in a count that nobody made. In general a right simulator is called unlike in 4 sets, a
    fault of twice the limit is found in all 200, and one of the limit is called within it in 2."""
    at = (kind, comparison, row, fault)
    if kind == "edges" and row == "set at the low edge" and simulator != "the limit" and n >= 90:
        return None  # too few items in the group
    if simulator == "right":
        return "unlike" if n < {("zinb", "weekdays", "FOODS_2", None): 23}.get(at, 4) else "within the limit"
    if simulator == "twice the limit":
        return "unlike" if n < {("edges", "daily_sales", "volume group 4", "k too small"): 141}.get(at, 200) else "not settled"
    return "within the limit" if n < {("nb", "high_days", "volume group 3", "tail too light"): 12}.get(at, 2) else "not settled"


def write_count(out, during=lambda: None) -> Path:
    """What analysis/realism/rates.py writes after 3 x 200 sets, with made_up() in the place of its sets and fits. In the slowest
    group only 28 sets of one kind have a size at which the tail is too light by twice the limit. `during` is called on the way."""
    config = json.loads(rates.CONFIG.read_text())

    def first_part(kind, seed, config):
        five, n = [f"volume group {g}" for g in range(1, 6)], seed - config["first_seed"][kind]
        rows = {"daily_sales": five, "zero_days": five, "weekdays": ["FOODS_1", "FOODS_2", "FOODS_3"], "prices": list(sides.SOURCES)[:3 if kind == "edges" else 1], "high_days": five}
        none = lambda fault, times, row: (fault, times, row) == ("tail too light", "twice the limit", "volume group 5") and not (kind == "nb" and n < 28)
        sizes = {fault: {times: {row: {"size": None if none(fault, times, row) else 2.0, "difference": None if none(fault, times, row) else x, "without": 0.0} for row in rows[f.comparison]}
                         for times, x in rates.TIMES.items()} for fault, f in rates.FAULTS.items()}
        return {"kind": kind, "seed": seed, "rows": rows, "sizes": sizes, "seconds": 0.0}

    def second_part(first, config):
        during()
        kind, n, rows = first["kind"], first["seed"] - config["first_seed"][first["kind"]], first["rows"]
        looks = {("right", "fitted", None): {(c, row): made_up(kind, "right", None, c, row, n) for c, of in rows.items() for row in of}}
        for times, values in (("twice the limit", "fitted"), ("the limit", "true")):
            for fault, f in rates.FAULTS.items():
                size = first["sizes"][fault][times]
                looks[times, values, fault] = {(f.comparison, row): made_up(kind, times, fault, f.comparison, row, n) if size[row]["size"] else None for row in rows[f.comparison]}
        return {"kind": kind, "seed": first["seed"], "verdicts": looks, "seconds": 0.0}

    out.mkdir(parents=True)
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("HARNESS_RUN_DIR", str(out))
        patch.setattr(rates.recovery, "last_commit", lambda path: "c0ffee")
        patch.setattr(rates, "first_part", first_part)
        patch.setattr(rates, "second_part", second_part)
        rates.main([])
    assert json.loads((out / "result.json").read_text())["metrics"]["sets"] == 3 * config["sets_of_each_kind"]
    return out


# ---------------------------------------------------------------- a finished report
@cache
def report_inputs():
    """(the arguments, the environment, the folder that is deleted at the end) of a call of the report's program."""
    run, folder = finished(), tempfile.TemporaryDirectory()
    w = next(k for k, x in enumerate(run.fitted["windows"]) if x["split"] == "dev")
    worlds = write_worlds(Path(folder.name) / "worlds", {store: runkit.world(run, store, w) for store in run.stores}, run.out / "blobs" / "parameters.json")
    count = write_count(Path(folder.name) / "R-20261228-000000-c0047e")
    return [str(run.folder), str(run.out), str(worlds), str(count), "--simulated"], {"HARNESS_RUN_KIND": "analysis", "HARNESS_INPUTS": f"R-1,{run.out.name},{count.name}"}, folder


def call_report(patch, out, argv=None, env=None):
    """The program from its command line on, but for the figure, which has tests of its own."""
    patch.setattr(storegym_world, "K_MAX", 1_000_000, raising=False)  # storegym has it once T2.6c's branch is merged
    patch.setattr(report.recovery, "last_commit", lambda path: "c0ffee")  # the definitions may be open in an editor
    patch.setattr(report, "fixed_before", lambda commit, run: True)  # and that commit is not a real one
    patch.setattr(realism, "figure", SimpleNamespace(draw=lambda source, target: target.write_text(f"drawn from {source.name}, {source.stat().st_size} bytes")), raising=False)
    out.mkdir(exist_ok=True)
    usual, usual_env, _ = report_inputs()
    for k, v in {**usual_env, "HARNESS_RUN_DIR": str(out), **(env or {})}.items():
        patch.setenv(k, v)
    report.main(argv or usual)


@cache
def reported() -> Path:
    """What the report's program wrote, made once for all tests."""
    out = Path(report_inputs()[2].name) / "out"
    with pytest.MonkeyPatch.context() as patch:
        call_report(patch, out)
    return out
