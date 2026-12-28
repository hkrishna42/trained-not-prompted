"""analysis/pilot.py, the first pilot's programs beside the runner (T3.3e). The answers are in docs/review_responses/T3.3e-expected.md, written before this
file and before that code; "P n" is a row of its section 11. Every run here is constructed, and test_pilot.py is another part: describe.py's."""
import datetime as dt
import json
import os
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import constructed as C
import numpy as np
import pytest
import simkit as K
import stores as S

from analysis import describe, products
from analysis import records as R

ROOT = Path(__file__).resolve().parents[2]
WORLDS, SEEDS, REFERENCES = (S.D1, S.D2), S.DEV_SEEDS, ("naive", "oracle", "hindsight")
PAIRS = [f"{w}/{s}" for w in WORLDS for s in SEEDS]  # u = 1 to 8
SKU_DAYS = {"short": 9, "medium": 6, "non_perishable": 3}
HASH = "a" * 64  # of the heuristic's file at attempt 0
PACK = [2, 3, 1, 4, 5, 6]


def pilot():
    """Imported here, so that before the code exists each test fails and the file still collects."""
    from analysis import pilot
    return pilot


def by_item(arm, u, n=None):
    """Section 2: an episode's profit by item on pair u. n: the heuristic's attempt."""
    v = S.values(arm, u)
    if arm == "bound":
        v[1] += 30
        v[3] += 14 * (u == 2)
    for item, more in {0: {1: -10}, 2: {3: 6 if u % 2 else -2}, 4: {5: 10}, 5: {1: 20}}.get(n, {}).items():
        v[item] += more
    return v


def sums(n, u):
    """Section 6's class sums, of attempts 0 and 5; every other arm and version has zeros."""
    zero, first = dict.fromkeys(SKU_DAYS, 0), n == 0
    clipped = zero | ({"short": {1: 4, 5: 1}.get(u, 0), "non_perishable": 3 * (u <= 4)} if first else {"medium": 6 * (u in (1, 2, 5, 6))} if n == 5 else {})
    revenue, own = (1000, 800 if u == 1 else 400) if u <= 4 else (3000, 900)
    return {"revenue": revenue, "cogs": revenue - own if first else revenue, "spoilage_cost": 0, "received_units_by_class": dict.fromkeys(SKU_DAYS, 100),
            "spoiled_units_by_class": zero | ({"short": 20 if u == 1 else 10} if first else {}),
            "unstocked_sku_days_by_class": zero | ({"short": 6 if u == 1 else 3} if first else {}),
            "order_clips_by_class": {k: {"clipped": clipped[k], "sku_days": d} for k, d in SKU_DAYS.items()}}


def moves(cases=((1,) * 6, (0,) * 6, (1,) * 6), first_item=3, empty=((2, 0), (1, 4)), there=None):
    """Three recorded days (section 9): item 0 at this price index and the others at list, and the cases ordered. empty: the (day, item) that open with nothing on
    hand; there: the price index on these, if it is another. Each of the three arrays shows the stock on one of the days."""
    price, stock, at = np.array([[first_item, 5, 5, 5, 5, 5]] * 3), np.ones((3, 6), int), tuple(np.array(empty).T)
    stock[at] = 0
    if there is not None:
        price[at] = there
    return {"price_index": price, "order_placed": np.array(cases)} | {
        name: stock * (np.arange(3) == day)[:, None] for day, name in enumerate(("sales", "spoiled", "on_hand_end"))}


def begin(lab, run, kind="analysis", campaign=None, label="analysis", mode="first", inputs=(), worlds="dev"):
    """The start of a run of the program itself, as the harness files it before the command begins."""
    lab.event("run_start", "run-operator", {"run_id": run, "arm": label, "kind": kind, "worlds": worlds, "campaign": campaign, "inputs": [*inputs], "freezes": {},
                                            "config_sha": None, "seed": None, "cmd": ["python", "-m", "analysis.pilot", mode, "--runs", "results"]})
    return run


class Pilot:
    """The constructed pilot of section 2: runs in the harness's and the runner's own formats. `add` {(arm or "bound", attempt or None, u, item): more}
    changes a profit."""

    def __init__(self, root, monkeypatch):
        self.root, self.env, self.lab, self.add, self.worlds, self.made = root, monkeypatch, C.Lab(root / "lab"), {}, {}, 0
        self.config = {"constructed": True, "stale": {}}
        for w, first in zip(WORLDS, (1, 5), strict=True):
            self.file(w, first)
        for module, name, value in ((R, "ROOT", root), (describe, "DEV_WORLDS", 2), (describe, "DEV_SEEDS", 4)):
            monkeypatch.setattr(module, name, value)

    def file(self, name, first, folder="worlds/open/dev", **moved):
        """A world file, which the runs after it play. first: its seed 1000 is pair u = first."""
        world = S.world(name, "dev", S.size(first), **moved)
        world["skus"]["case_pack"] = PACK
        path = f"{folder}/{name}.json"
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(world))
        shift = moved.get("shift") or {}
        self.lab.moved[name] = C.PLAIN | {"base_world_id": moved.get("base_world_id"), "shift_family": shift.get("factor"), "shift_level": shift.get("value")}
        self.worlds[name] = SimpleNamespace(path=path, sha=R.sha(file), first=first)

    def run(self, arm, n=None, *, kind="dev", on=WORLDS, seeds=SEEDS, campaign=None, exit=0, change=None, plans=None, days=None, ended=True):
        """One run. n: the heuristic's attempt. exit: other than 0 for a crash, without records. change(records, skus): what it writes otherwise. plans: the
        planner's, by item. days {world: its recorded days}: an official run's. Its ID."""
        lab = self.lab
        lab.now += dt.timedelta(minutes=1)
        rid = f"R-{lab.now:%Y%m%d-%H%M%S}-{len(lab.events):06x}"
        lab.event("run_start", "run-operator", {
            "run_id": rid, "arm": arm, "kind": kind, "worlds": "dev", "campaign": campaign, "inputs": [], "freezes": {}, "config_sha": None, "seed": None,
            "cmd": [*C.START, "--arm", arm, "--world", *(self.worlds[w].path for w in on), "--seeds", *map(str, seeds)]})
        records, skus = [], []
        for w, s in ((w, s) for w in on for s in seeds):
            u = self.worlds[w].first + s % 1000
            v, bound = (by_item(x, u, n) + [self.add.get((x, n, u, i), 0) for i in range(6)] for x in (arm, "bound"))
            r = lab.record(arm, w, s, None, rid, campaign, "dev", "dev") | sums(n, u) | {
                "world_sha256": self.worlds[w].sha, "days_run": 3, "sku_days": 18, "profit": v.sum(), "profit_before_tail": v.sum() - 20 - 14 * (n == 4),
                "hindsight_bound": bound.sum() if arm == "hindsight" else None}
            report = {"hindsight": {"bound": bound.sum(), "skus": [{"bound": b, "status": 0} for b in bound]},
                      "oracle": {"replans": int(u <= 4), "skus": [{"method": m} for m in plans or S.KINDS[S.size(u)]]},
                      "oracle-list": {"replans": 0, "skus": [{"method": "exact"}] * 6}}.get(arm)
            records.append(r)
            skus.append({k: r[k] for k in ("arm", "run_id", "world_id", "eval_seed", "train_seed", "world_sha256")} | {
                "profit_by_sku": v.tolist(), "reference_report": report, "static_profit": None, "constructed": True})
        if change:
            change(records, skus)
        folder = lab.runs / rid
        (folder / "trajectories").mkdir(parents=True)
        if exit == 0:
            for name, rows in ("episodes", records), ("by_sku", skus):
                (folder / f"{name}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
            for w in days or {}:
                np.savez_compressed(folder / "trajectories" / f"{w}__seed1000.npz", **days[w])
            (folder / "result.json").write_text(json.dumps({"constructed": True, "metrics": {"episodes": len(records)}}))
            if arm == "heuristic":
                (folder / "arm_process.jsonl").write_text("".join(json.dumps(
                    {"constructed": True, "world_id": r["world_id"], "eval_seed": r["eval_seed"], "files": {"experiments/arms/heuristic.py": HASH if n == 0 else "b" * 64}}) + "\n" for r in records))
        if ended:
            lab.event("run_end", "run-operator", {"run_id": rid, "exit": exit, "seconds": 1.0, "metrics": None, "files": {
                f.relative_to(folder).as_posix(): {"sha": R.sha(f), "bytes": f.stat().st_size} for f in sorted(folder.rglob("*")) if f.is_file()}})
        return rid

    def references(self, *arms, **more):
        return [self.run(arm, **more) for arm in arms or REFERENCES]

    def attempts(self, *which, first=True, zero=("dev", None)):
        """The heuristic's loop: attempt 0 with its decision, then these attempts; None is one that crashed. zero: attempt 0's kind and campaign. The runs that
        ended ok."""
        if first:
            decision = self.lab.decision(f"Attempt 0 of the heuristic is the file with the sha256 {HASH}.")
            which = (0, *which)
        runs = [self.run("heuristic", n, kind=kind, campaign=campaign, exit=int(n is None)) for n in which for kind, campaign in [zero if n == 0 else ("tune", None)]]
        if first:
            self.config["attempts"] = {"heuristic": {"attempt_0": runs[:1], "decision": decision, "hash": HASH, "stale": {}, "no_attempt": {}}}
        return [run for run, n in zip(runs, which, strict=True) if n is not None]

    def whole(self, *which):
        return [*self.references(*REFERENCES, "oracle-list"), *self.attempts(*which)]

    def folder(self):
        self.made += 1
        out = self.root / f"out-{self.made}"
        out.mkdir()
        return out

    def read(self, mode, inputs, kind="analysis", more=(), own=None, **config):
        """Runs the program as the harness does, and gives its open and its closed file. own: its run, if that has started before."""
        out, file = self.folder(), self.root / f"config-{self.made}.json"
        own = own or begin(self.lab, f"R-t{self.made}", kind)
        self.lab.save()
        file.write_text(json.dumps(self.config | config))
        for name, value in {"KIND": kind, "DIR": str(out), "ID": own}.items():
            self.env.setenv(f"HARNESS_RUN_{name}", value)
        self.env.setenv("HARNESS_CONFIG", str(file))
        self.env.setenv("HARNESS_INPUTS", ",".join(inputs))
        pilot().main([mode, "--ledger", str(self.lab.ledger), "--runs", str(self.lab.runs), *more], constructed=True)
        return [json.loads((out / name).read_text()) for name in ("constructed_result.json", "blobs/constructed_closed.json")]

    def refused(self, mode, inputs, words, **more):
        """The message of a refusal. Nothing is written, and it names no item and no amount."""
        with pytest.raises((R.Refused, ValueError), match=words) as e:
            self.read(mode, inputs, **more)
        assert not list((self.root / f"out-{self.made}").rglob("*.json"))
        return str(e.value)


@pytest.fixture
def lab(tmp_path, monkeypatch):
    return Pilot(tmp_path, monkeypatch)


@pytest.fixture
def small_groups(monkeypatch):
    """The limit of section 4 at a size that six items can reach."""
    return lambda ten: monkeypatch.setattr(products, "TEN", ten)


def rows(file, table, **where):
    found = file.get("tables", file).get(table, [])
    return [r for r in found if all(r[k] == v for k, v in where.items())]


def one(file, table, **where):
    (row,) = rows(file, table, **where)
    return row


def near(fraction):
    return pytest.approx(float(Fraction(fraction)), abs=1e-9)


# ------------------------------------------------------------------------------------------------- 5. the first runs
def test_the_gap_by_pair(lab):
    o, _ = lab.read("first", lab.references())
    assert [(r["pair"], r["D"], r["D_h_over_D"], r["D_over_J_oracle"]) for r in rows(o, "gap_by_pair")] == [
        *((PAIRS[i], "200.0", "1.520" if i == 1 else "1.450", "0.870") for i in range(4)), *((PAIRS[i], "400.0", "1.225", "0.930") for i in range(4, 8))]
    assert {r["on"] for r in rows(o, "gap_by_pair")} == {"development worlds"} and not rows(o, "pairs_without_a_gap") and not rows(o, "small_gaps")


def test_the_ceiling(lab, small_groups):
    """Over all SKU-pairs that were not planned exactly, and by kind of plan. Q: with ten as the limit every group of this store is closed."""
    inputs = lab.references()
    o, closed = lab.read("first", inputs)
    assert {r["kind"]: (r["items"], r["sku_pairs"], r["over_D"]) for r in rows(closed, "ceiling")} == {
        "all that are not exact": (4, 28, near("294/2400")), "restricted": (2, 8, near("80/2400")), "age-blind": (1, 4, near("40/2400")),
        "base-stock": (0, 0, 0), "age-aware": (2, 16, near("174/2400"))}
    assert [(r["kind"], r["items"]) for r in rows(o, "ceiling")] == [("all that are not exact", 4), ("restricted", 2), ("age-blind", 1), ("base-stock", 0), ("age-aware", 2)]
    assert [r["kind"] for r in rows(o, "ceiling") if "over_D" in r] == ["base-stock"] and "sku_pairs" not in one(o, "ceiling", kind="restricted")
    small_groups(3)
    o, _ = lab.read("first", inputs)
    assert {r["kind"]: r["over_D"] for r in rows(o, "ceiling") if "over_D" in r} == {"all that are not exact": "0.122", "base-stock": "0.000"}
    assert "perfect information" in one(o, "ceiling", kind="all that are not exact")["note"]


@pytest.mark.parametrize(("ten", "whole", "kinds"), [(4, False, {"base-stock"}), (3, True, {"base-stock"}), (2, True, {"base-stock", "age-aware"}), (1, True, {
    "restricted", "age-blind", "base-stock", "age-aware"})])
def test_no_closed_part_of_the_ceiling_follows_from_the_open_ones(lab, small_groups, ten, whole, kinds):
    """The sum over all SKU-pairs follows from the table by pair. So with 4 items not exact and 3 exact neither may stand at a limit of 4: the three would
    follow. At 2 the one item of the age-blind plans would follow from the others, so the smallest of them is closed with it."""
    small_groups(ten)
    o, _ = lab.read("first", lab.references())
    there = {r["kind"] for r in rows(o, "ceiling") if "over_D" in r}
    assert there == kinds | ({"all that are not exact"} if whole else set())


@pytest.mark.parametrize(("plans", "kinds"), [
    (("exact", "exact", "age-blind-3", "restricted", "restricted", "restricted"), {"all that are not exact", "base-stock", "age-aware"}),
    (("exact", "restricted", "restricted", "base-stock-7", "base-stock-7", "base-stock-7"), {"age-blind", "base-stock", "age-aware"})])
def test_the_plan_of_one_item_does_not_follow_from_the_kinds_beside_it(lab, small_groups, plans, kinds):
    """At a limit of 2, where the smallest open kind is closed with the one item. Else the age-blind item of the first store would be all that are not exact less the
    restricted ones, and the exact item of the second would be the whole store less the two kinds."""
    small_groups(2)
    o, _ = lab.read("first", [lab.run("naive"), lab.run("oracle", plans=plans), lab.run("hindsight")])
    assert {r["kind"] for r in rows(o, "ceiling") if "over_D" in r} == kinds


def test_what_stands_by_item_is_closed(lab):
    o, closed = lab.read("first", lab.references())
    got = {r["item"]: (r["class"], r["D"], r["share_of_gap"]) for r in rows(closed, "gap_by_sku")}
    assert got == {i: (k, d, near(f"{d}/2400")) for i, (k, d) in enumerate((("short", 480), ("non_perishable", 1120), ("short", 160), ("short", 240), ("medium", 80), ("medium", 320)))}
    assert len(rows(closed, "sku_pairs")) == 48
    r = one(closed, "sku_pairs", pair=PAIRS[1], item=3)
    assert (r["J_naive"], r["J_oracle"], r["bound"], r["plan"]) == (10, 40, 64, "age-aware-z1.0:+0.5-g0")
    assert not {"gap_by_sku", "sku_pairs", "naive_ahead_by_sku"} & o["tables"].keys() and "age-aware-z" not in json.dumps(o)
    assert not [r for table in o["tables"].values() for r in table if "item" in r or any(isinstance(v, list) for v in r.values())]


def test_what_the_gap_is_made_of_and_the_count_that_is_held_back(lab, small_groups):
    """5.4's lists are products.lists's. How many plans had no markdown is in the closed file alone, at any limit (10.1). With the limit of ten no kind of plan with
    an item is open here: Q-042 would let them out, and its answer is not on file (event 3506)."""
    inputs = lab.references()
    o, _ = lab.read("first", inputs)
    assert {r["kind"] for r in rows(o, "gap_by_kind") if "share_of_gap" in r or "share_of_items" in r} == {"base-stock"}
    small_groups(1)
    o, closed = lab.read("first", inputs)
    assert {r["kind"]: (r["share_of_items"], r["share_of_gap"]) for r in rows(closed, "gap_by_kind")} == {
        "exact": (near("5/12"), near("8/15")), "restricted": (near("1/6"), near("1/10")), "age-blind": (near("1/12"), near("1/15")), "base-stock": (0, 0),
        "age-aware": (near("1/3"), near("3/10"))}
    assert one(o, "gap_by_kind", kind="age-aware")["share_of_gap"] == "0.300"
    assert one(o, "gap", on="development worlds")["planned_again"] == 4 and one(o, "gap", on="development worlds")["sum_of_D"] == "2400.0"
    assert (one(closed, "markdown_zero")["plans"], one(closed, "markdown_zero")["of"]) == (8, 16)
    assert "plans" not in one(o, "markdown_zero") and "10.1" in one(o, "markdown_zero")["note"]


def test_the_count_of_plans_without_a_markdown_stays_closed_when_every_arm_is_frozen(lab, small_groups):
    small_groups(1)
    for arm in describe.BUDGET:
        lab.lab.event("freeze", "lead", {"name": f"arm:{arm}", "paths": [], "tree": "t", "files": 1, "version": 1})
    o, _ = lab.read("first", lab.references())
    assert "plans" not in one(o, "markdown_zero")


def test_naive_ahead_of_the_planner(lab, small_groups):
    o, closed = lab.read("first", lab.references())
    assert one(o, "naive_ahead")["items"] == one(o, "naive_ahead")["sku_pairs"] == 0 and not rows(closed, "naive_ahead_by_sku")
    lab.add = {("naive", None, 3, 4): 12, ("naive", None, 6, 4): 10 + 1e-9}  # at u = 6 it is ahead by rounding alone (P4)
    inputs = lab.references()
    o, closed = lab.read("first", inputs)
    assert one(closed, "naive_ahead") | {"on": ""} == {"on": "", "items": 1, "sku_pairs": 1, "over_D": pytest.approx(2 / 2378)}
    assert [(r["pair"], r["item"], r["amount"], r["plan"]) for r in rows(closed, "naive_ahead_by_sku")] == [(PAIRS[2], 4, 2.0, "exact")]
    assert one(o, "naive_ahead")["items"] == 1 and not {"sku_pairs", "over_D"} & one(o, "naive_ahead").keys() and not rows(o, "naive_ahead_by_sku")
    small_groups(1)
    assert one(lab.read("first", inputs)[0], "naive_ahead")["over_D"] == "0.001"


def test_a_pair_without_a_gap(lab):
    lab.add = {("oracle", None, 2, 5): -250}
    o, closed = lab.read("first", lab.references())
    r = one(o, "gap_by_pair", pair=PAIRS[1])
    assert (r["D"], r["D_h_over_D"], r["D_over_J_oracle"]) == ("-50.0", "", "")
    assert one(o, "pairs_without_a_gap")["pair"] == one(o, "gap_pairs_left_out")["pair"] == PAIRS[1]
    assert one(closed, "ceiling", kind="all that are not exact")["over_D"] == near("544/2150")  # P2


def test_a_small_gap_is_listed_and_stays(lab):
    lab.add = {("oracle", None, 1, 1): -185}
    o, closed = lab.read("first", lab.references())
    assert [(r["pair"], r["D"], r["median_D"], r["arm"], r["NS"]) for r in rows(o, "small_gaps")] == [
        (PAIRS[0], "15.0", "200.0", "naive", "0.000"), (PAIRS[0], "15.0", "200.0", "oracle", "1.000"), (PAIRS[0], "15.0", "200.0", "hindsight", "19.333")]
    assert one(closed, "gap", on="development worlds")["pairs"] == 8


def test_no_pair_with_a_gap(lab):
    lab.add = {("oracle", None, u, 1): -500 for u in range(1, 9)}
    o, _ = lab.read("first", lab.references())
    assert len(rows(o, "pairs_without_a_gap")) == 8 and not rows(o, "ceiling") and one(o, "gap", on="development worlds")["pairs"] == 0


def test_an_arm_may_have_several_runs_and_the_runs_may_be_official(lab):
    inputs = [lab.run(arm, on=(w,), kind="official", campaign="pilot-v1") for arm in REFERENCES for w in WORLDS]
    o, _ = lab.read("first", inputs)
    assert len(rows(o, "gap_by_pair")) == 8 and o["inputs"] == sorted(inputs) and "official" in o["made_from"] and o["mode"] == "first"


def test_every_input_is_on_the_result_and_no_figure_is_a_claim(lab, capsys):
    inputs = lab.references()
    o, _ = lab.read("first", inputs)
    assert o["inputs"] == sorted(inputs) and "dev" in o["made_from"] and "claim" in o["made_from"] and o["last_event"][0] == len(lab.lab.events)
    assert one(o, "dev_held_to_the_bound")["compared"] == 24 and one(o, "products_held_to_the_bound")["above"] == 0
    assert "claims" not in o and not list(lab.root.rglob("*claims*")) and not capsys.readouterr().out


# ------------------------------------------------------------------------------------------------- 6. the loop so far
LOOP = (1, 2, None, 4, 5)  # attempt 3 crashed


def test_the_verdict_on_each_attempt(lab):
    inputs = lab.whole(*LOOP)
    o, _ = lab.read("versions", inputs)
    got = rows(o, "attempts")
    assert [(r["arm"], r["ended"], r["m"], r["c"], r["mean_e"], r["kept"], r["refused_by"]) for r in got] == [
        ("heuristic, attempt 0", "scored", "", "", "", "yes", ""), ("heuristic, attempt 1", "scored", "0.037500", "0.009449", "0.037500", "yes", ""),
        ("heuristic, attempt 2", "scored", "0.007500", "0.012101", "0.007500", "no", "c"), ("heuristic, attempt 3", "other", "", "", "", "", ""),
        ("heuristic, attempt 4", "scored", "0.037500", "0.009449", "-0.015000", "no", "tail"), ("heuristic, attempt 5", "scored", "0.075000", "0.018898", "0.075000", "yes", "")]
    assert [r["run"] for r in got if r["ended"] == "scored"] == inputs[4:] and {r["audit"] for r in got} == {""} and [r["pairs"] for r in got] == [8, 8, 8, "", 8, 8]
    r = one(o, "loop")
    assert (r["attempts"], r["left_of_30"], r["kept_version"], r["stop"]) == (5, 25, "heuristic, attempt 5", "")


def test_the_verdict_stands_on_the_pairs_that_have_a_gap(lab):
    """4.2: "Pairs with `D` at or below 0 are listed and left out, and 30 becomes the number of pairs left" (U1, event 4767; D-0525). Attempt 2 is attempt 0 once more,
    and is held against attempt 1."""
    lab.add = {("oracle", None, 2, 5): -250}
    o, _ = lab.read("versions", [*lab.whole(1), *lab.attempts(0, first=False, zero=("tune", None))])
    assert [(r["pairs"], r["m"], r["c"], r["mean_e"], r["kept"], r["refused_by"], r["audit"]) for r in rows(o, "attempts")] == [
        (7, "", "", "", "yes", "", ""), (7, "0.035714", "0.010102", "0.035714", "yes", "", ""), (7, "-0.035714", "0.010102", "-0.035714", "no", "c, tail", "")]
    assert one(o, "pairs_without_a_gap")["pair"] == PAIRS[1]
    r = one(o, "loop")
    assert (r["kept_version"], r["stop"]) == ("heuristic, attempt 1", "")


def test_attempt_0_in_several_runs(lab):
    """One run for each world: the verdicts and the scores are the same, and the row names both."""
    inputs = lab.whole(*LOOP)
    one_run, _ = lab.read("versions", inputs)
    both = [lab.run("heuristic", 0, on=(w,)) for w in WORLDS]
    lab.config["attempts"]["heuristic"]["attempt_0"] = both
    several, _ = lab.read("versions", inputs[:4] + both + inputs[5:])
    assert one(several, "attempts", arm="heuristic, attempt 0")["run"] == ", ".join(both)
    for table in "attempts", "loop", "scores", "store":
        assert [r | {"run": ""} for r in rows(several, table)] == [r | {"run": ""} for r in rows(one_run, table)]


def test_a_search_on_train_worlds_is_no_attempt(lab):
    """4.10's search inside an attempt is a run of kind dev under the arm's name (event 4512): the loop does not count it, and it is no input."""
    inputs, searches = lab.whole(1), []
    for _ in range(2):
        searches.append(lab.run("heuristic", 2, kind="dev"))
        lab.lab.events[-2]["data"]["worlds"] = "train"
    inputs += lab.attempts(5, first=False)
    o, _ = lab.read("versions", inputs)
    assert [r["run"] for r in rows(o, "attempts")] == inputs[4:] and one(o, "loop")["attempts"] == 2
    lab.refused("versions", [*inputs, searches[0]], f"{searches[0]} of heuristic is an input, and no table of this program reads it")


@pytest.mark.parametrize(("mode", "break_it", "words"), [("first", {"seeds": SEEDS[:-1]}, "0 rows on the pair"), ("versions", {}, "a single pair has D above 0")])
def test_what_the_keep_rule_refuses_is_a_refusal_of_this_program(lab, mode, break_it, words):
    """keep.py raises a ValueError, and the command line shows a Refused as its one line."""
    lab.add = {("oracle", None, u, 1): -500 for u in range(2, 9)} if mode == "versions" else {}
    inputs = lab.whole() if mode == "versions" else [*lab.references("naive", "oracle"), *lab.references("hindsight", **break_it)]
    with pytest.raises(R.Refused, match=words):
        lab.read(mode, inputs)


def test_the_intervals_that_are_printed(lab, small_groups, monkeypatch):
    """Section 14: how many there are in each table, and the null value under which each is put (7.5)."""
    nulls, put = {}, products.Page.put

    def spy(self, name, *args, null="none", **more):
        nulls.setdefault(name, set()).add(null)
        put(self, name, *args, null=null, **more)
    monkeypatch.setattr(products.Page, "put", spy)
    small_groups(1)
    inputs = lab.whole(*LOOP)

    def printed(o):
        found = {table: sum(bool(v) for r in of for k, v in r.items() if k.endswith("_95")) for table, of in o["tables"].items()}
        return {table: n for table, n in found.items() if n}
    assert printed(lab.read("versions", inputs)[0]) == {"scores": 45, "store": 38, "pricing_share": 2, "without_naives_losses": 2}
    assert (nulls["pricing_share"], nulls["without_naives_losses"], nulls["store"]) == ({"0"}, {"none", "0"}, {"none"})
    assert not printed(lab.read("first", inputs[:3])[0]) and not printed(lab.read("shifts", bitten(lab))[0])


def test_the_scores_of_every_version(lab):
    o, _ = lab.read("versions", lab.whole(*LOOP))
    got = {r["arm"]: r for r in rows(o, "scores")}
    assert {arm: (r["mean"], r["iqm"], r["mean_NS_h"], r["mean_profit"]) for arm, r in got.items()} == {
        "naive": ("0.000", "0.000", "0.000", "30.0"), "oracle": ("1.000", "1.000", "0.749", "330.0"), "hindsight": ("1.346", "1.337", "1.000", "421.8"),
        "oracle-list": ("0.825", "0.850", "0.623", "285.0"), "heuristic, attempt 0": ("0.338", "0.338", "0.245", "120.0"),
        "heuristic, attempt 1": ("0.375", "0.375", "0.272", "130.0"), "heuristic, attempt 2": ("0.383", "0.378", "0.278", "132.0"),
        "heuristic, attempt 4": ("0.412", "0.412", "0.300", "140.0"), "heuristic, attempt 5": ("0.450", "0.450", "0.327", "150.0")}
    assert got["oracle"]["mean_NS_h_95"] == "0.741 to 0.753" and got["heuristic, attempt 5"]["mean_NS_h_95"] == "0.322 to 0.329"
    assert [arm for arm, r in got.items() if r["note"]] == ["heuristic, attempt 5"] and "best of up to six versions on the pairs it was chosen on" in got["heuristic, attempt 5"]["note"]
    assert all("4 evaluation seeds per world" in r["warning"] and "development worlds" in r["warning"] for r in got.values())


def test_the_pricing_share_and_the_two_figures_beside_the_triggers(lab, small_groups):
    small_groups(1)
    o, _ = lab.read("versions", lab.whole(*LOOP))
    r = one(o, "pricing_share")
    assert (r["mean"], r["mean_95"], r["iqm"], r["iqm_95"], r["pairs"]) == ("0.175", "0.150 to 0.225", "0.150", "0.150 to 0.200", 8)
    got = {r["figure"]: (r["mean"], r["mean_95"], r["items"]) for r in rows(o, "without_naives_losses")}
    assert got == {"NS_dev(heuristic)": ("0.454", "0.454 to 0.454", 5), "PS_dev": ("0.137", "0.101 to 0.208", 5)}  # of the kept version, not of attempt 0
    assert one(o, "plans_of_oracle_list", kind="exact")["share_of_items"] == "1.000"  # its plans are read too (D-0419 (4))


def test_the_pricing_share_is_over_the_pairs_with_a_gap(lab):
    lab.add = {("oracle", None, 2, 5): -250}
    o, _ = lab.read("versions", lab.whole())
    r = one(o, "pricing_share")
    assert (r["mean"], r["mean_95"], r["iqm"], r["iqm_95"], r["pairs"]) == ("0.171", "0.143 to 0.229", "0.140", "0.140 to 0.220", 7)
    assert one(o, "pairs_without_a_gap")["pair"] == PAIRS[1] and one(o, "scores", arm="oracle-list")["pairs"] == 7


def test_the_figures_by_class_and_version(lab):
    """With the limit as it is, only the margin may stand: each class of this store has at most three items."""
    o, closed = lab.read("versions", lab.whole(*LOOP))
    got = {(r["figure"], r["arm"], r["group"]): (r["value"], r["value_95"]) for r in rows(closed, "store")}
    first, fifth = "heuristic, attempt 0", "heuristic, attempt 5"

    def is_(value, lo, hi):
        return near(value), [near(lo), near(hi)]
    assert got["clipped at capacity", first, "short"] == is_("5/72", "0", "13/72")
    assert got["clipped at capacity", first, "non_perishable"] == is_("1/2", "1/2", "1/2")
    assert got["clipped at capacity", fifth, "medium"] == is_("1/2", "1/8", "7/8")
    assert got["unstocked", first, "short"] == is_("3/8", "1/3", "11/24")
    assert got["written off", first, "short"] == is_("9/80", "1/10", "11/80")
    assert got["realised gross margin", first, "whole store"] == is_("7/20", "13/40", "2/5")
    versions = [f"heuristic, attempt {n}" for n in (0, 1, 2, 4, 5)]
    assert {(f, a) for f, a, _ in got} == {(f, a) for f in ("clipped at capacity", "unstocked") for a in versions} | {("unstocked", a) for a in ("naive", "oracle")} | {
        (f, a) for f in ("written off", "realised gross margin") for a in (first, "naive", "oracle")}
    assert {k for f, _, k in got if f == "written off"} == {"short", "medium"} and {k for f, _, k in got if f == "clipped at capacity"} == {*SKU_DAYS}

    there = {(r["figure"], r["arm"], r["group"]): r.get("value") for r in rows(o, "store")}
    assert there.keys() == got.keys() and there["realised gross margin", first, "whole store"] == "0.350"
    assert {k for (_, _, k), value in there.items() if value is not None} == {"whole store"}
    assert "ten items" in one(o, "store", figure="unstocked", arm=first, group="short")["note"]


@pytest.mark.parametrize(("ten", "there"), [(4, set()), (3, {"short"}), (2, {"short"}), (1, {*SKU_DAYS})])
def test_a_class_is_open_from_ten_items_on(lab, small_groups, ten, there):
    """Short life has three items, medium life two and the rest one. At a limit of 2 medium life is closed with the item that never spoils, which would follow from
    the others. How few items the days are of does not matter: at u = 5 the clipped day is one item's (event 4150)."""
    small_groups(ten)
    o, _ = lab.read("versions", lab.whole(*LOOP))
    got = {(r["figure"], r["group"]): r.get("value") for r in rows(o, "store", arm="heuristic, attempt 0")}
    assert {k for (_, k), value in got.items() if value is not None} == there | {"whole store"}
    assert not there or [got[figure, "short"] for figure in ("clipped at capacity", "unstocked", "written off")] == ["0.069", "0.375", "0.113"]


def test_attempt_0_alone(lab):
    o, _ = lab.read("versions", lab.whole())
    assert [r["arm"] for r in rows(o, "attempts")] == ["heuristic, attempt 0"] and one(o, "loop")["kept_version"] == "heuristic, attempt 0"
    assert one(o, "scores", arm="heuristic, attempt 0")["note"]


@pytest.mark.parametrize(("which", "stop"), [((None, None, None), True), ((None, None), False), ((None, 1, None, None), False), ((1, None, None, None), True),
                                             ((None, None, None, 1), False)])
def test_three_crashes_in_a_row(lab, which, stop):
    o, _ = lab.read("versions", lab.whole(*which))
    assert bool(one(o, "loop")["stop"]) == stop and one(o, "loop")["attempts"] == len(which)
    assert not stop or "for the same reason" in one(o, "loop")["stop"] and "a person" in one(o, "loop")["stop"]


def test_three_crashes_that_show_differently(lab):
    """One cause can show as a signal once and as a Python error the next time, so a person reads the messages here too (P5)."""
    inputs = lab.whole(None, None, None)
    lab.lab.events[-1]["data"] |= {"exit": -9, "files": {}}
    stop = one(lab.read("versions", inputs)[0], "loop")["stop"]
    assert "differently" in stop and "a person" in stop


def test_why_an_attempt_crashed_is_read_from_the_files_on_record(lab):
    inputs, folder = lab.whole(None), lab.lab.runs / lab.lab.events[-1]["data"]["run_id"]
    lab.lab.events[-1]["data"] |= {"exit": -9, "files": {}}
    o, _ = lab.read("versions", inputs)
    assert rows(o, "attempts")[1]["ended"] == "a signal (9)"
    (folder / "result.json").write_text(json.dumps({"constructed": True, "infrastructure_failure": {"cause": "x"}}))
    lab.refused("versions", inputs, f"{folder.name}: .*result.json")


def test_a_run_without_an_end_is_listed(lab):
    inputs = lab.whole(1)
    lab.run("heuristic", 2, kind="tune", ended=False)
    o, _ = lab.read("versions", inputs)
    assert [r["ended"] for r in rows(o, "attempts")] == ["scored", "scored", "no end on record"]


def test_what_an_audit_is_asked_for(lab):
    lab.add = {("heuristic", 1, u, 1): 50 * S.size(u) for u in range(1, 9)} | {("bound", None, u, 1): 100 for u in range(1, 9)}
    o, _ = lab.read("versions", lab.whole(1, 2))
    assert one(o, "attempts", arm="heuristic, attempt 1")["audit"] == "gain above 0.25"
    stop = one(o, "loop")["stop"]
    assert "audit of heuristic, attempt 1," in stop and "attempt 2" not in stop and "closed" in stop


def test_the_pilot_ends_with_attempt_5(lab):
    inputs = lab.whole(*LOOP)
    later = lab.attempts(5, first=False)
    o, _ = lab.read("versions", inputs)
    assert len(rows(o, "attempts")) == 6 and one(o, "loop")["attempts"] == 5
    lab.refused("versions", inputs + later, later[0])


# ------------------------------------------------------------------------------------------------- 3. what is refused
def test_the_kind_of_run_that_each_program_is(lab):
    inputs = lab.whole()
    for mode, kind, needed in (("first", "dev", "analysis"), ("versions", "official", "analysis"), ("count", "analysis", "dev or official"), ("count", "tune", "dev or official"),
                               ("shifts", "dev", "analysis"), ("move", "official", "dev")):
        lab.refused(mode, inputs, f"{mode} is a run of kind {needed}, and this is one of kind {kind}", kind=kind)


@pytest.mark.parametrize(("own", "theirs", "plays"), [
    (("dev", None), ("dev", None), True), (("dev", None), ("tune", None), True), (("dev", "try"), ("tune", "try"), True), (("official", "pilot-v1"), ("official", "pilot-v1"), True),
    (("official", "pilot-v1"), ("tune", None), False), (("official", "pilot-v1"), ("dev", "pilot-v1"), False), (("dev", None), ("official", "pilot-v1"), False),
    (("dev", "pilot-v1"), ("official", "pilot-v1"), False), (("official", None), ("official", None), False), (("official", "dev-v1"), ("official", "dev-v1"), False),
    (("dev", "pilot-v1"), ("dev", None), False), (("dev", None), ("dev", "pilot-v1"), False)])
def test_the_count_and_attempt_0_are_of_one_kind_and_campaign(lab, own, theirs, plays):
    """Section 7's table. What is let through is stopped by the next rule, before an episode: its process has not the settings that the runner gives an arm."""
    lab.env.delenv("PYTHONHASHSEED", raising=False)
    inputs = lab.attempts(zero=theirs)
    text = lab.refused("count", inputs, "the runner starts an arm" if plays else "campaign", kind=own[0], own=begin(lab.lab, "R-own", *own))
    assert plays or inputs[0] in text or own[0] == "official" and "pilot-v1" in text


def test_a_count_that_declares_no_worlds(lab):
    """The word stands in each row (5.1), so every one of them would differ from attempt 0's."""
    inputs = lab.attempts()
    assert inputs[0] in lab.refused("count", inputs, "declared worlds", kind="dev", own=begin(lab.lab, "R-own", "dev", worlds=None))


def test_the_label_of_the_official_count(lab):
    """The analysis would read one with the arm's label as that arm in a version that no decision names, and refuse its whole campaign. A dev run is read by nothing."""
    lab.env.delenv("PYTHONHASHSEED", raising=False)
    for own, words in (("official", "pilot-v1"), "heuristic.*analysis"), (("dev", None), "the runner starts an arm"):
        inputs = lab.attempts(zero=own)
        lab.refused("count", inputs, words, kind=own[0], own=begin(lab.lab, f"R-{own[0]}", *own, label="heuristic"))


def tamper(table, **fields):
    """A change of what a run writes: of the episode on D2-1 with seed 1002."""
    def change(records, skus):
        for r in {"records": records, "skus": skus}[table]:
            if (r["world_id"], r["eval_seed"]) == ("D2-1", 1002):
                r.update({k: v(r) if callable(v) else v for k, v in fields.items()})
    return change


AT = "D2-1/1002"
CASES = {  # what the planner's run has otherwise, and the message
    "another sha256": ({"change": tamper("records", world_sha256="0" * 64)}, f"oracle/{AT}/-.*sha256"),
    "constrained": ({"change": tamper("records", base_world_id="D9", pricing_regime="constrained")}, f"oracle/{AT}/-"),
    "another family": ({"change": tamper("records", world_family="train")}, f"oracle/{AT}/-"),
    "a shifted world": ({"change": tamper("records", base_world_id="D9", shift_family="d_L", shift_level=4)}, f"oracle/{AT}/-.*no development world that this program reads"),
    "no line by item": ({"change": lambda records, skus: skus.pop()}, "oracle/D2-1/1003/-.*no line in by_sku.jsonl"),
    "items that do not add up": ({"change": tamper("skus", profit_by_sku=lambda r: [x + 1 for x in r["profit_by_sku"]])}, f"oracle/{AT}/-.*do not add up"),
    "a line with five items": ({"change": tamper("skus", profit_by_sku=lambda r: [sum(r["profit_by_sku"][:2]), *r["profit_by_sku"][2:]])}, f"oracle/{AT}/-.*number of SKUs"),
    "a pair is missing": ({"seeds": SEEDS[:3]}, "oracle.*1003"),
    "a kind of plan that 4.5 does not have": ({"plans": ("exact",) * 5 + ("guess",)}, "oracle/D1-1/1000/-.*kinds of plan"),
    "another kind of run": ({"kind": "smoke"}, "no official, tuning or dev run"),
    "it crashed": ({"exit": 1}, "ended ok"),
}


@pytest.mark.parametrize("case", CASES)
def test_what_a_run_may_not_be(lab, case):
    more, words = CASES[case]
    inputs = [lab.run("naive"), lab.run("oracle", **more), lab.run("hindsight")]
    lab.refused("first", inputs, words)


def test_a_pair_that_two_runs_have(lab):
    inputs = [*lab.references(), lab.run("oracle", seeds=(1001,), on=("D1-1",))]
    lab.refused("first", inputs, "oracle has 2 rows.*1001")


def test_the_arms_that_a_mode_reads(lab):
    inputs = lab.whole()
    lab.refused("first", inputs[:2], "hindsight")
    lab.refused("first", inputs[:4], "oracle-list")
    lab.refused("versions", [*inputs[:3], inputs[4]], "oracle-list")


def test_the_worlds_and_the_seeds_are_the_evaluators(lab):
    lab.refused("first", lab.references(on=("D1-1",)), "1 dev world.*2")
    lab.refused("first", lab.references(seeds=(1001, 1002, 1003)), "naive.*1000")


def test_the_world_file(lab):
    inputs = lab.references()
    file = lab.root / lab.worlds["D2-1"].path
    text = file.read_text()
    file.write_text(text + " ")
    lab.refused("first", inputs, "D2-1.*sha256")
    file.unlink()
    lab.refused("first", inputs, "D2-1.*no world file")


def test_two_files_of_one_world(lab):
    inputs = [lab.run("naive")]
    lab.file("D2-1", 5, folder="worlds/again", disposal_rate=0.5)
    lab.refused("first", [*inputs, lab.run("oracle"), lab.run("hindsight")], "/D2-1/1000/-.*world file")


def test_an_item_that_the_worlds_do_not_have_alike(lab):
    """Item 4 is of medium life in the first world and of short life in the second; then the second has an item more than the runs."""
    def shelf_lives(change):
        world = json.loads((lab.root / lab.worlds["D2-1"].path).read_text())
        change(world["skus"]["shelf_life"])
        (lab.root / lab.worlds["D2-1"].path).write_text(json.dumps(world))
        lab.worlds["D2-1"].sha = R.sha(lab.root / lab.worlds["D2-1"].path)
    shelf_lives(lambda own: own.__setitem__(4, own[0]))
    _, closed = lab.read("first", lab.references())
    assert [r["class"] for r in rows(closed, "gap_by_sku")] == ["short", "non_perishable", "short", "short", "medium or short", "medium"]
    shelf_lives(lambda own: own.append(0))
    lab.refused("first", lab.references(), "naive/D2-1/1000/-.*number of SKUs")


def test_bounds_that_do_not_add_up(lab):
    def change(records, skus):
        skus[5]["reference_report"]["skus"][2]["bound"] += 1
    lab.refused("first", [*lab.references("naive", "oracle"), lab.run("hindsight", change=change)], "hindsight/D2-1/1001/-.*do not add up")


def test_no_score_on_any_pair(lab):
    lab.add = {("oracle", None, u, 1): -500 for u in range(1, 9)}
    lab.refused("versions", lab.whole(1), "no pair has D above 0")


def test_a_file_that_is_not_the_one_on_record(lab):
    inputs = lab.references()
    file = lab.lab.runs / inputs[1] / "by_sku.jsonl"
    file.write_text(file.read_text().replace("exact", "restricted"))
    lab.refused("first", inputs, f"{inputs[1]}.*by_sku.jsonl")


def test_the_configuration(lab):
    inputs = lab.references()
    lab.refused("first", inputs, "fallback", fallback="D-0001")
    lab.refused("first", inputs, "stale", stale={inputs[0]: lab.lab.decision("The run is stale.")})
    lab.refused("versions", [*inputs, *lab.references("oracle-list")], "attempt 0")


def test_nothing_is_read_that_came_after_the_start_of_the_run(lab):
    """An attempt that started later is none of this loop, and every input had ended by then."""
    inputs = lab.whole(1)
    own, n = begin(lab.lab, "R-own"), len(lab.lab.events)
    later = lab.run("heuristic", 2, kind="tune")
    o, _ = lab.read("versions", inputs, own=own)
    assert [r["run"] for r in rows(o, "attempts")] == inputs[4:] and o["last_event"][0] == n
    lab.refused("versions", [*inputs, later], f"{later} had not ended ok when this run started", own=own)
    lab.refused("versions", inputs, "no start of R-none, this run itself", own="R-none")
    between = lab.run("heuristic", 5, kind="tune", change=lambda *_: begin(lab.lab, "R-between"))
    lab.refused("versions", [*inputs, later, between], f"{between} had not ended ok when this run started", own="R-between")


def test_a_constructed_file_is_no_evidence(lab, monkeypatch):
    """The same call without the test's own word that the files are constructed. The first file stops it, and each of the others is asked for the same."""
    lab.read("first", lab.references())
    argv, config, asked = ["first", "--ledger", str(lab.lab.ledger), "--runs", str(lab.lab.runs)], Path(os.environ["HARNESS_CONFIG"]).name, set()
    with pytest.raises(R.Refused, match=f"{config} is constructed"):
        pilot().main(argv)
    monkeypatch.setattr(R, "evidence", lambda rows, file, constructed: asked.add((Path(file).name, constructed)) or rows)
    monkeypatch.setenv("HARNESS_RUN_DIR", str(lab.folder()))
    pilot().main(argv)
    assert asked == {(name, False) for name in (config, lab.lab.ledger.name, "episodes.jsonl", "by_sku.jsonl", "D1-1.json", "D2-1.json")}


@pytest.mark.parametrize(("arm", "item", "more", "words"), [
    ("oracle", 0, 500.25, "^one episode is above the hindsight bound of its pair: oracle/D1-1/1001/- of R-"),
    ("oracle", 4, 11.25, "^on at least one item, .*oracle/D1-1/1001/- of R-")])
def test_an_episode_above_its_bound(lab, arm, item, more, words):
    """D-0345, by episode and by item. The message has no amount and no item's place."""
    lab.add = {(arm, None, 2, item): more}
    text = lab.refused("first", lab.references(), words)
    assert ".25" not in text and not re.search(r"item \d", text)


def test_a_version_above_its_bound(lab):
    lab.add = {("heuristic", 2, 7, 0): 1000}
    lab.refused("versions", lab.whole(1, 2), "heuristic/D2-1/1002/- of R-")


def test_every_attempt_that_ended_is_read(lab):
    inputs = lab.whole(1, 2)
    lab.refused("versions", inputs[:-2] + inputs[-1:], inputs[-2])
    lab.refused("versions", inputs[:4] + inputs[5:], inputs[4])


def test_a_run_that_the_configuration_takes_out_of_the_loop(lab):
    """After it the loop has one attempt fewer, and the run may be no input any more."""
    inputs = lab.whole(1, 2)
    lab.config["attempts"]["heuristic"]["no_attempt"] = {inputs[-2]: lab.lab.decision("It was a trial of the command.")}
    o, _ = lab.read("versions", inputs[:-2] + inputs[-1:])
    assert [r["run"] for r in rows(o, "attempts")] == [inputs[4], inputs[-1]]
    lab.refused("versions", inputs, inputs[-2])


# ------------------------------------------------------------------------------------------------- 7. the count
def two_episodes():
    """Section 7's two episodes of 8 days: which SKU-days are unstocked, and what one case was expected to earn."""
    bare, earns = np.zeros((2, 8, 6), bool), np.full((2, 8, 6), -1.0)
    for episode, item, days in (0, 0, (1, 2, 3)), (0, 2, (6, 7)), (0, 4, (0, 1, 2)), (1, 3, (2, 3, 4, 5)):
        bare[episode, list(days), item] = True
    for episode, day, item, value in (0, 3, 0, 0.5), (0, 7, 2, 1e-6), (0, 1, 4, 0.0), (1, 5, 3, 2.0), (0, 5, 0, 9.0), (1, 0, 4, 3.0):  # the last two with stock
        earns[episode, day, item] = value
    earns[:, :, 1] = np.nan  # it never spoils, so it has no case rule
    return bare, earns


def test_the_count_by_hand():
    got = pilot().tally(*two_episodes(), np.array(["short", "non_perishable", "short", "short", "medium", "medium"]))
    assert got == {"short": {"items": 3, "unstocked_sku_days": 9, "unstocked_items": 3, "a_case_expected": 3, "expected_items": 3},
                   "medium": {"items": 2, "unstocked_sku_days": 3, "unstocked_items": 1, "a_case_expected": 0, "expected_items": 0}}


@pytest.mark.parametrize(("ten", "metrics"), [(10, {}), (3, {"short": 3}), (2, {"short": 3}), (1, {"short": 3, "medium": 0})])
def test_which_classes_of_the_count_may_stand(small_groups, ten, metrics):
    """As in `versions`. A class that is held back is not in the metrics, which the harness copies into the public ledger."""
    small_groups(ten)
    life, page = np.array(["short", "non_perishable", "short", "short", "medium", "medium"]), products.Page(pilot().A.Results(first=True))
    assert pilot().put_count(page, pilot().tally(*two_episodes(), life), pilot().by_class(life[None])[1]) == metrics
    for k, items, *days in ("short", 3, 9, 3, 3, 3), ("medium", 2, 3, 1, 0, 0):
        r = one(page.res.tables, "unstocked", group=k)
        names = ("unstocked_sku_days", "unstocked_items", "a_case_expected", "expected_items")
        assert r["items"] == items and bool(r["note"]) == (k not in metrics) and [r.get(name) for name in names] == (days if k in metrics else [None] * 4)
    assert one(page.res.closed, "unstocked", group="medium")["unstocked_sku_days"] == 3


def the_estimates():
    """Section 7's table of the estimate by block: eight pairs, two blocks of 30 days; within a block the estimate moves around its mean."""
    swing = np.where(np.arange(30) % 2, 0.02, -0.02)

    def episode(u):
        levels = np.array([[0.5, 7.0, 0.8, 0.9, 0.2, 5.0], [0.4, 7.0, 0.9, 0.1, 0.18 if u == 1 else 0.1, 5.0]])
        return np.concatenate([levels[0] + swing[:, None], levels[1] + swing[:, None]]) * (2 if u == 2 else 1)
    sold = np.array([14, 11.2, 27, 28, 5.6, 140]) / 28  # a day: item 2 is one unit below the limit of 1, and item 3 is on it; item 1 never spoils
    page = products.Page(pilot().A.Results(first=True))
    pilot().put_estimates(page, [episode(u) for u in range(1, 9)], [sold] * 8, np.array(["short", "non_perishable", "short", "short", "medium", "medium"]),
                          [(w, s) for w in WORLDS for s in SEEDS])
    return page.res.tables["estimate_by_block"]


def test_the_estimate_by_block_by_hand(small_groups):
    small_groups(1)
    found = the_estimates()
    got = {(r["group"], r["level"]): (r["ratio"], r["ratio_95"], r["ratio_of_means"], r["ratio_of_means_95"], r["items"]) for r in found}
    ones = ("1.000", "1.000 to 1.000") * 2
    assert got == {("short", "days 0 to 29"): (*ones, 2), ("short", "days 30 to 59"): ("0.963", "0.963 to 0.963", "1.000", "1.000 to 1.000", 2),
                   ("medium", "days 0 to 29"): (*ones, 1), ("medium", "days 30 to 59"): ("0.550", "0.500 to 0.650", "0.544", "0.500 to 0.650", 1),
                   ("short and medium", "days 0 to 29"): (*ones, 3),
                   ("short and medium", "days 30 to 59"): ("0.825", "0.808 to 0.858", "0.939", "0.933 to 0.953", 3)}
    assert all("above 1 without any drift" in r["note"] for r in found)


def test_the_two_ratios_can_point_in_opposite_directions(small_groups):
    small_groups(1)
    page, episode = products.Page(pilot().A.Results(first=True)), np.repeat([[0.04, 0.16], [0.08, 0.08]], 30, axis=0)
    pilot().put_estimates(page, [episode] * 8, [np.full(2, 0.1)] * 8, np.array(["short", "short"]), [(w, s) for w in WORLDS for s in SEEDS])
    r = one(page.res.tables, "estimate_by_block", group="short", level="days 30 to 59")
    assert (r["ratio"], r["ratio_of_means"]) == ("1.250", "0.800")


@pytest.mark.parametrize(("ten", "there"), [(10, set()), (3, {"short and medium"}), (2, {"short and medium"}), (1, {"short", "medium", "short and medium"})])
def test_which_groups_of_the_estimate_may_stand(small_groups, ten, there):
    small_groups(ten)
    assert {r["group"] for r in the_estimates() if r.get("ratio")} == there


def test_no_perishable_sells_less_than_one_a_day():
    page = products.Page(pilot().A.Results(first=True))
    pilot().put_estimates(page, [np.ones((60, 2))] * 8, [np.ones(2)] * 8, np.array(["short", "medium"]), [(w, s) for w in WORLDS for s in SEEDS])
    assert {r["items"] for r in page.res.tables["estimate_by_block"]} == {0} and not any(r.get("ratio") for r in page.res.tables["estimate_by_block"])


# -- on a simulated store, with the runner's own files
STORES, TIMES = {"Q1-1": 10**9, "Q2-1": 4}, (1000, 1001)  # with their Q_max
SHORT, MEDIUM = [0, 2, 3], [4, 5]
PROGRAM = "from analysis import describe, pilot, products\ndescribe.DEV_WORLDS, describe.DEV_SEEDS = 2, {}\n{}\npilot.main(constructed=True)"


def erratic(name, key, q_max):
    """Six items for 60 days. Item 0 is a department of its own: a 3-day life, the smallest margin and very erratic sales, so that on some mornings its
    department has sold nothing on the weekdays of today and tomorrow and one case would still pay (protocol 13.5; event 2792). A case of item 4 seldom does."""
    n, mean = 6, [1.5, 6.0, 0.4, 0.6, 0.3, 9.0]
    return K.make_world(n=n, t=60, w=28, h=28, f=14, family="dev", world_id=name, world_key=key, q_max=q_max, sku={
        "dept": [0, 1, 1, 1, 1, 1], "shelf_life": [3, 0, 5, 7, 8, 21], "lead_time": [1, 2, 1, 1, 1, 1], "case_pack": [1, 12, 1, 2, 6, 6], "list_price": [4.0] * n,
        "unit_cost": [3.0, 2.8, 2.2, 2.2, 2.2, 2.6], "elasticity": [-4.0, -1 / 0.3, -1 / 0.45, -1 / 0.45, -1 / 0.45, -1 / 0.35], "price_range": [[2, 6]] * n,
        "dispersion": [0.1, 2.0, 0.5, 0.5, 1.0, 2.0], "log_base": np.tile(np.log(mean), (88, 1)).tolist()})


def played(root, run, *command, kind="dev", files=()):
    """A command as the harness would start it on development worlds."""
    folder = root / "runs" / run
    folder.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env |= {"HARNESS_RUN_KIND": kind, "HARNESS_WORLDS": "dev", "HARNESS_RUN_DIR": str(folder), "HARNESS_RUN_ID": run, "PYTHONPATH": str(ROOT), **dict(files)}
    done = subprocess.run([sys.executable, *command], cwd=ROOT, env=env, capture_output=True, text=True, check=False, timeout=600)
    return folder, done


@pytest.fixture(scope="module")
def simulated(tmp_path_factory):
    """Attempt 0's episodes on two simulated stores, played by the runner, and the ledger that names them."""
    root = tmp_path_factory.mktemp("simulated")
    worlds = {name: erratic(name, 77 + i, q_max) for i, (name, q_max) in enumerate(STORES.items())}
    paths = [root / f"{name}.json" for name in STORES]
    for path, world in zip(paths, worlds.values(), strict=True):
        path.write_text(json.dumps(world))
    evaluate = ["-m", "experiments.evaluate", "--arm", "heuristic", "--world", *map(str, paths), "--seeds", *map(str, TIMES)]
    folder, done = played(root, "R-first", *evaluate)
    assert done.returncode == 0, done.stderr
    digest = json.loads((folder / "arm_process.jsonl").read_text().splitlines()[0])["files"]["experiments/arms/heuristic.py"]
    return SimpleNamespace(root=root, worlds=worlds, folder=folder, cmd=["python", *evaluate], digest=digest)


class Again:
    """The count on the simulated stores, with attempt 0's files as a test changes them."""

    def __init__(self, simulated, root):
        self.it, self.root, self.lab, self.n = simulated, root, C.Lab(root / "lab"), 0
        self.first = self.lab.runs / "R-first"
        self.first.mkdir()
        for name in ("episodes.jsonl", "by_sku.jsonl", "arm_process.jsonl", "result.json"):
            (self.first / name).write_text((simulated.folder / name).read_text())

    def alter(self, name, i, **fields):
        lines = [json.loads(x) for x in (self.first / name).read_text().splitlines()]
        lines[i].update(fields)
        (self.first / name).write_text("".join(json.dumps(x) + "\n" for x in lines))

    def count(self, change="", digest=None, official=False, **settings):
        """Runs the program; change: a line of code before it. official: this run and attempt 0's are, in pilot-v1. settings: what its process has otherwise.
        (its process, its open file, its closed file)."""
        lab, self.n, (kind, campaign) = self.lab, self.n + 1, ("official", "pilot-v1") if official else ("dev", None)
        for i in range(4) if official else ():
            self.alter("episodes.jsonl", i, campaign=campaign)
        d = lab.decision(f"Attempt 0 has the sha256 {digest or self.it.digest}.")
        lab.event("run_start", "run-operator", {"run_id": "R-first", "arm": "heuristic", "kind": kind, "worlds": "dev", "campaign": campaign, "inputs": [], "freezes": {},
                                                "config_sha": None, "seed": None, "cmd": self.it.cmd})
        lab.event("run_end", "run-operator", {"run_id": "R-first", "exit": 0, "seconds": 1.0, "files": {
            f.name: {"sha": R.sha(f), "bytes": f.stat().st_size} for f in self.first.iterdir()}})
        begin(lab, f"R-again-{self.n}", kind, campaign, mode="count", inputs=["R-first"])
        lab.save()
        config = self.root / "config.json"
        config.write_text(json.dumps({"stale": {}, "attempts": {"heuristic": {"attempt_0": ["R-first"], "decision": d, "hash": digest or self.it.digest, "stale": {}, "no_attempt": {}}}}))
        folder, done = played(self.root, f"R-again-{self.n}", "-c", PROGRAM.format(2, change), "count", "--ledger", str(lab.ledger), "--runs", str(lab.runs), kind=kind,
                              files={"HARNESS_CONFIG": str(config), "HARNESS_INPUTS": "R-first", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1",
                                     "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"} | settings)
        files = [json.loads(f.read_text()) if (f := folder / name).is_file() else None for name in ("constructed_result.json", "blobs/constructed_closed.json")]
        lab.event("run_end", "run-operator", {"run_id": folder.name, "exit": done.returncode, "seconds": 1.0, "files": {}})
        return SimpleNamespace(done=done, folder=folder, open=files[0], closed=files[1])

    def as_the_paper_reads_it(self, got):
        """What describe.framing takes from an official count, by the function that it asks (section 13)."""
        run, used = R.started(self.lab.events)[got.folder.name], set()
        run.result = got.open
        log = SimpleNamespace(config={"e_c_run": run.id, "stale": {}}, runs={run.id: run})
        return describe.cases_expected(SimpleNamespace(log=log), {"R-first"}, used), used == {run.id}


@pytest.fixture
def again(simulated, tmp_path):
    return Again(simulated, tmp_path)


def second_count(worlds):
    """From the arm's own observations: the SKU-days without stock, those on which one case pays by the arm's own rule, the arm's estimates and the perishables
    that sold less than one a day, episodes by days by items. It also shows that the plain version asked for more than Q_max on the second store."""
    import experiments.evaluate as ev
    from experiments.tests.plain_hstar import Plain
    H, found, above = ev.load_arm("heuristic"), {"bare": [], "pays": [], "rate": [], "slow": []}, 0
    for name, seed in ((name, seed) for name in STORES for seed in TIMES):
        env = K.env_for({k: v for k, v in worlds[name].items() if k != "data_origin"} | {"family": "small"})
        act, plain = H.make(env.observation_space, env.action_space, 0), Plain(H.THETA)

        def policy(o, t, act=act, plain=plain, q_max=STORES[name]):
            nonlocal above
            a, perishable = act(o), o["shelf_life"] > 0
            rate = act.__closure__[act.__code__.co_freevars.index("rate")].cell_contents
            found["rate"].append(rate)
            found["bare"].append((o["on_hand"].sum(1) + o["pipeline"].sum(1) == 0) & (a["order"] == 0))
            found["pays"].append(perishable & (H.best_case(rate, np.clip(np.full(6, 5), *o["price_range"].T.astype(int)), o)[1] > 0))
            if t == 0:
                found["slow"].append(perishable & (o["sales_hist"].mean(1) < 1))
            above += max(plain(o)[1]) > q_max
            return a
        K.rollout(env, policy, seed, 60)
    assert above
    return {k: np.array(v).reshape(4, -1, 6) for k, v in found.items()}


def test_the_count_on_a_simulated_store(simulated, again):
    """The rows are equal, and the numbers are those of a second count."""
    got = again.count("products.TEN = 1")
    assert got.done.returncode == 0, got.done.stderr
    assert not got.done.stdout and not rows(got.open, "differences")
    a, b = ([json.loads(x) for x in file.read_text().splitlines()] for file in (simulated.folder / "episodes.jsonl", got.folder / "played_again.jsonl"))
    assert [r | {"run_id": ""} for r in a] == [r | {"run_id": ""} for r in b] and {r["run_id"] for r in b} == {"R-again-1"}
    assert {f.name for f in got.folder.iterdir()} == {"played_again.jsonl", "constructed_result.json", "blobs"}, "an episodes.jsonl would be a second look (7.1)"

    own = second_count(simulated.worlds)
    bare, both = ({k: int(x[:, :, i].sum()) for k, i in (("short", SHORT), ("medium", MEDIUM))} for x in (own["bare"], own["bare"] & own["pays"]))
    assert both["short"] > 0 < bare["medium"] and got.open["metrics"] == {"episodes": 4, "store_days": 240, "e_c": both}
    assert {r["group"]: r["unstocked_sku_days"] for r in rows(got.open, "unstocked")} == bare == {k: sum(r["unstocked_sku_days_by_class"][k] for r in a) for k in bare}

    mean = own["rate"].reshape(4, 2, 30, 6).mean(2)
    ratios = np.where(own["slow"][:, 0], mean[:, 1] / mean[:, 0], np.nan)
    start, end = (np.where(own["slow"][:, 0], mean[:, j], 0) for j in (0, 1))
    second = {r["group"]: (r["items"], r["ratio"], r["ratio_of_means"]) for r in rows(got.closed, "estimate_by_block", level="days 30 to 59")}
    assert second == {k: ((~np.isnan(ratios[:, i])).any(0).sum(), pytest.approx(np.nanmean(ratios[:, i])), pytest.approx(end[:, i].sum() / start[:, i].sum()))
                      for k, i in (("short", SHORT), ("medium", MEDIUM), ("short and medium", SHORT + MEDIUM))}
    assert {(r["ratio"], r["ratio_of_means"]) for r in rows(got.closed, "estimate_by_block", level="days 0 to 29")} == {(1.0, 1.0)}
    assert all(of_ratios > of_means for _, of_ratios, of_means in second.values()) and second["medium"][1] > 1 > second["medium"][2]  # P7, on the runner's own files


def test_the_official_count(again):
    """In pilot-v1 on attempt 0's official runs: its rows have their campaign, so they are equal. It repeats the dev count: the two differ in the run and the campaign
    alone (section 10). Its two numbers are what 13.5's sentences take."""
    before, got = again.count("products.TEN = 1"), again.count("products.TEN = 1", official=True)
    assert before.done.returncode == got.done.returncode == 0, before.done.stderr + got.done.stderr
    a, b = ([json.loads(x) for x in (run.folder / "played_again.jsonl").read_text().splitlines()] for run in (before, got))
    assert {(r["campaign"], r["run_id"]) for r in b} == {("pilot-v1", "R-again-2")} and [r | {"campaign": None, "run_id": "R-again-1"} for r in b] == a
    assert (got.open["metrics"], got.open["tables"], got.closed) == (before.open["metrics"], before.open["tables"], before.closed) and not rows(got.open, "differences")
    assert not (got.folder / "episodes.jsonl").exists()
    assert again.as_the_paper_reads_it(got) == ((got.open["metrics"]["e_c"], {}), True) and got.open["metrics"]["e_c"].keys() == {"short", "medium"}


def test_a_row_that_differs(again):
    """No number of the count is given then, in either file, and the open one names the pair and the fields alone. The paper says how many episodes differ."""
    again.alter("episodes.jsonl", 2, profit_before_tail=1.5, sales_units=7)
    got = again.count("products.TEN = 1", official=True)
    assert got.done.returncode == 0, got.done.stderr
    assert again.as_the_paper_reads_it(got) == (({}, {"episodes_played_again": 4, "episodes_that_differ": 1, "episodes_with_another_price_or_order": 0}), True)
    assert [(r["pair"], r["fields"], r["sku_days"]) for r in rows(got.open, "differences")] == [("Q2-1/1000", "profit_before_tail, sales_units", 0)]
    assert got.open["metrics"] == {"episodes": 4, "store_days": 240} and not {"unstocked", "estimate_by_block"} & (got.open["tables"].keys() | got.closed.keys())
    assert "1.5" not in json.dumps(got.open["tables"])


@pytest.mark.parametrize(("change", "item"), [
    ("return [price[0], price[1] + (o['weekday'][3] == 1 and self.past[0][-1][0] == 2), *price[2:]], cases", 1),
    ("return price, [*cases[:4], cases[4] + 1, cases[5]]", 4)])
def test_a_sku_day_on_which_the_two_versions_differ(again, change, item):
    """The second version is given another price or another order on some SKU-days of one item. The closed file has which they are; the open one has the pairs, and
    how many such SKU-days there are."""
    got = again.count("import numpy\nclass Other(pilot.Plain):\n    def __call__(self, o):\n        price, cases = super().__call__(o)\n"
                      f"        {change}\npilot.Plain = Other")
    assert got.done.returncode == 0, got.done.stderr
    table, which = rows(got.open, "differences"), rows(got.closed, "different_sku_days")
    assert len(table) == 4 and all(r["fields"] == "" for r in table) and which and {r["item"] for r in which} == {item}
    assert "e_c" not in got.open["metrics"] and "different_sku_days" not in got.open["tables"]
    assert sum(r["sku_days"] for r in table) == len(which) and all((r["items"], r["sku_days"] > 0) == (1, True) for r in table) and (len(which) == 240) == (item == 4)


@pytest.mark.parametrize(("alter", "words"), [
    (lambda x: (x.first / "episodes.jsonl").write_text("".join(f"{line}\n" for line in (x.first / "episodes.jsonl").read_text().splitlines()[:-1])), "Q2-1.*1001"),
    (lambda x: [x.alter("arm_process.jsonl", i, files={"experiments/arms/heuristic.py": "e" * 64}) for i in range(4)], "experiments/arms/heuristic.py")])
def test_what_is_refused_before_an_episode_is_played(again, alter, words):
    alter(again)
    got = again.count(digest="e" * 64 if "heuristic.py" in words else None)
    assert got.done.returncode and not list(got.folder.iterdir())
    assert re.search(words, got.done.stderr), got.done.stderr


def test_the_arm_gets_the_settings_that_the_runner_gives_it(again):
    got = again.count(OMP_NUM_THREADS="4")
    assert got.done.returncode and not list(got.folder.iterdir()) and "OMP_NUM_THREADS=1" in got.done.stderr


# ------------------------------------------------------------------------------------------------- 8. the shifted dev worlds
def index_of(root, *names, end=6, leave_out=(), w=28):
    """An index with these dev worlds, a train world and each family-direction's levels, those of lead time up to `end`. w: the days before the episode."""
    levels = []
    for f, way, values in (("s_b", "down", (0.7, 0.5, 1 / 3)), ("s_b", "up", (1.4, 2.0, 3.0)), ("s_D", "down", (-0.2, -0.4, -0.5)), ("s_D", "up", (0.3, 0.6, 1.0)),
                           ("d_L", "up", range(1, end + 1)), ("f_S", "down", (0.8, 0.6, 0.5)), ("f_S", "up", (1.3, 1.6, 2.0)), ("s_c", "down", (-0.1, -0.2, -0.3)),
                           ("s_c", "up", (0.1, 0.3, 3 / 7))):
        levels += [{"name": f"{f}.{way}{k}", "factor": f, "direction": way, "level": k, "value": v} for k, v in enumerate(values, 1) if (f, way) not in leave_out]
    worlds = []
    for i, (name, family) in enumerate([*((n, "dev") for n in names), ("T1-1", "train")]):
        path = f"open/{family}/{name}.json"
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(json.dumps(K.make_world(n=3, t=12, w=w, params_seed=i, family=family, world_id=name)))
        worlds.append({"path": path, "world_id": name, "family": family, "base_world_id": None, "sha256": R.sha(root / path)})
    file = root / "index.json"
    file.write_text(json.dumps({"levels": levels, "worlds": worlds}))
    return file


@pytest.mark.parametrize(("end", "files"), [(6, 20), (4, 18)])
def test_the_shifted_worlds(lab, end, files):
    import storegym
    index = index_of(lab.root / "set", "Q1-1", "Q2-1", end=end)
    o, _ = lab.read("move", [], kind="dev", more=("--index", str(index)))
    out = lab.root / f"out-{lab.made}" / "blobs"
    table = rows(o, "shifted_worlds")
    assert len(table) == files == len(list(out.glob("Q*.json")))
    r = one(o, "shifted_worlds", world_id="Q2-1.s_b.down3")
    base = index.parent / "open/dev/Q2-1.json"
    assert (r["base_world_id"], r["base_sha256"], r["factor"], r["value"], r["level"]) == ("Q2-1", R.sha(base), "s_b", 1 / 3, 3)
    made = json.loads((out / "Q2-1.s_b.down3.json").read_text())
    assert R.sha(out / "Q2-1.s_b.down3.json") == r["sha256"] and made["family"] == "dev" and made["shift"] == {"factor": "s_b", "value": 1 / 3}
    assert made == storegym.world.moved(json.loads(base.read_text()), "s_b.down3", shift={"factor": "s_b", "value": 1 / 3})
    assert sorted(r["value"] for r in table if (r["factor"], r["base_world_id"]) == ("d_L", "Q1-1")) == sorted({4, end})


def test_a_set_of_worlds_that_is_not_the_index(lab):
    index = index_of(lab.root / "set", "Q1-1", "Q2-1")
    more = ("--index", str(index))
    lab.refused("move", [], "f_S up", kind="dev", more=("--index", str(index_of(lab.root / "less", "Q1-1", "Q2-1", leave_out=[("f_S", "up")]))))
    lab.refused("move", [], r"lead time .*\+4", kind="dev", more=("--index", str(index_of(lab.root / "short", "Q1-1", "Q2-1", end=3))))
    lab.refused("move", [], "3 dev worlds.*2", kind="dev", more=("--index", str(index_of(lab.root / "three", "Q1-1", "Q2-1", "Q3-1"))))
    lab.refused("move", [], r"Q1-1\.d_L\.up6: W: must cover the longest true lead time", kind="dev", more=("--index", str(index_of(lab.root / "early", "Q1-1", "Q2-1", w=8))))
    file = index.parent / "open/dev/Q2-1.json"
    file.write_text(file.read_text() + " ")
    lab.refused("move", [], "Q2-1.*sha256", kind="dev", more=more)


# ------------------------------------------------------------------------------------------------- 9. whether a shift moves the planner
LEVELS = [("s_b", 1 / 3), ("s_b", 3.0), ("s_D", -0.5), ("s_D", 1.0), ("d_L", 4), ("d_L", 6), ("f_S", 0.5), ("f_S", 2.0), ("s_c", -0.3), ("s_c", 3 / 7)]
LATER = ((2, 2, 2, 2, 1, 2), (0, 1, 0, 0, 0, 0), (1,) * 6)
EMPTY = {S.D1: ((2, 0), (1, 4), (1, 0), (2, 4)), S.D2: ((2, 0), (1, 4), (2, 3))}  # at lead time +4: (day, item)


def bitten(lab, levels=LEVELS, nominal=None, leave_out=(), **more):
    """Section 9: the planner's official runs, without a shift and on both worlds at each level. nominal: what its run there has otherwise."""
    runs = [lab.run("oracle", kind="official", campaign="pilot-v1", **{"days": dict.fromkeys(WORLDS, moves()), **(nominal or {})})]
    for f, x in levels:
        late = (f, x) == ("d_L", 4)
        for w, first in zip(WORLDS, (1, 5), strict=True):
            if (f, x, w) in leave_out:
                continue
            name = f"{w}.{f}.{x:.3f}"
            lab.file(name, first, base_world_id=w, shift={"factor": f, "value": x})
            days = moves(LATER, 4 if w == S.D1 else 3, EMPTY[w]) if late else moves()
            runs.append(lab.run("oracle", kind="official", campaign="pilot-v1", on=(name,), **{
                "seeds": (1000,), "days": {name: days}, "plans": S.LATE if late else None, **more}))
    return runs


def test_whether_a_shift_moves_the_planner(lab, small_groups):
    inputs = bitten(lab)
    o, closed = lab.read("shifts", inputs)
    r = one(closed, "shifts", curve="d_L up", level=4)
    assert (r["mean_price"], r["units_per_sku_day"], r["units_per_order"]) == (near("117/116"), near("61/42"), near("122/91"))
    assert r["mean_price_by_world"] == [near("59/58"), 1] and r["mean_price_with_stock_by_world"] == [near("278/273"), near("584/585")]
    assert (r["mean_price_with_stock"], r["share_without_stock_nominal"], r["share_without_stock"]) == (near("380/377"), near("1/9"), near("7/36"))
    exact = one(closed, "shifts_exact_at_both", curve="d_L up", level=4)
    assert (exact["mean_price_with_stock"], exact["share_without_stock_nominal"], exact["share_without_stock"]) == (1, near("2/9"), near("1/3"))
    assert (exact["items"], exact["sku_pairs"], exact["mean_price"], exact["units_per_sku_day"], exact["units_per_order"]) == (2, 3, 1, near("23/22"), near("23/22"))
    changed = one(closed, "shifts_kind_changed", curve="d_L up", level=4)
    assert (changed["items"], changed["sku_pairs"]) == (3, 5)

    r = one(o, "shifts", curve="d_L up", level=4)
    assert (r["mean_price"], r["mean_price_range"], r["units_per_sku_day"], r["units_per_order"], r["note"]) == ("1.009", "1.000 to 1.017", "1.452", "1.341", "")
    assert (r["mean_price_with_stock"], r["mean_price_with_stock_range"], r["share_without_stock_nominal"], r["share_without_stock"]) == ("1.008", "0.998 to 1.018", "0.111", "0.194")
    assert (r["units_per_sku_day_range"], r["units_per_order_range"]) == ("1.452 to 1.452", "1.341 to 1.341") and not any("by_world" in k for k in r)
    assert {r["warning"] for table in ("shifts", "shifts_exact_at_both") for r in rows(o, table) if "mean_price" in r} == {
        "one evaluation seed for each of 2 development worlds, and no interval (8.9)"}
    assert {(r["curve"], r["note"]) for r in rows(o, "shifts") if r["note"]} == {
        (f"{f} {way}", "did not change the oracle's behaviour on dev worlds") for f in ("s_b", "s_D", "f_S", "s_c", "d_L") for way in ("down", "up") if (f, way) != ("d_L", "down")}
    assert len(rows(o, "shifts")) == 10 and [r["level"] for r in rows(o, "shifts", curve="d_L up")] == [4, 6]
    still = one(o, "shifts", curve="f_S up")
    assert (still["mean_price"], still["units_per_sku_day"], still["units_per_order"]) == ("1.000", "1.000", "1.000")
    assert one(o, "shifts_kind_changed", curve="f_S up")["sku_pairs"] == 0 and one(closed, "shifts_exact_at_both", curve="f_S up")["sku_pairs"] == 5
    r = one(o, "shifts_kind_changed", curve="d_L up", level=4)  # the two numbers of SKU-pairs stand whatever they are, and the figures from ten items on (event 4150)
    assert (r["items"], r["sku_pairs"], r["note"]) == (3, 5, "")
    r = one(o, "shifts_exact_at_both", curve="d_L up", level=4)
    assert (r["items"], r["sku_pairs"]) == (2, 3) and "ten items" in r["note"]
    assert not {"mean_price", "mean_price_with_stock", "share_without_stock_nominal", "share_without_stock", "units_per_sku_day", "units_per_order"} & r.keys()
    small_groups(2)
    r = one(lab.read("shifts", inputs)[0], "shifts_exact_at_both", curve="d_L up", level=4)
    assert (r["mean_price"], r["units_per_sku_day"], r["units_per_order"], r["note"]) == ("1.000", "1.045", "1.045", "")


def on_every_level(first, second=None):
    """These recorded days on both worlds at each level, or the second ones on the second world."""
    return {f"{w}.{f}.{x:.3f}": second or first if w == S.D2 else first for f, x in LEVELS for w in WORLDS}


@pytest.mark.parametrize(("days", "figures"), [(moves(first_item=5), ("30/29", "40/39", 1, 1)), (moves(LATER), (1, 1, "61/42", "122/91"))])
def test_a_shift_that_moves_the_price_or_the_orders_alone(lab, days, figures):
    """8.9 has the words for a family "that changes neither"."""
    o, closed = lab.read("shifts", bitten(lab, days=on_every_level(days)))
    r = one(closed, "shifts", curve="s_b up")
    assert tuple(r[k] for k in ("mean_price", "mean_price_with_stock", "units_per_sku_day", "units_per_order")) == tuple(map(near, figures))
    assert not one(o, "shifts", curve="s_b up")["note"]


def test_only_the_number_of_empty_days_changes(lab):
    """On an empty shelf the planner has the lowest price, and no price that a customer sees moves: the mean price does, and the row says through what (P13)."""
    before, after = (moves(first_item=5, empty=empty, there=0) for empty in (((2, 0),), ((2, 0), (1, 1), (0, 4), (2, 5))))
    o, closed = lab.read("shifts", bitten(lab, nominal={"days": dict.fromkeys(WORLDS, before)}, days=on_every_level(after)))
    names = ("mean_price", "mean_price_with_stock", "units_per_sku_day", "units_per_order", "share_without_stock_nominal", "share_without_stock")
    for table, figures in ("shifts", ("32/35", 1, 1, 1, "1/18", "4/18")), ("shifts_exact_at_both", ("13/15", 1, 1, 1, 0, "4/15")):
        assert tuple(one(closed, table, curve="s_b up")[k] for k in names) == tuple(map(near, figures))
    note = one(o, "shifts", curve="s_b up")["note"]
    assert "nothing on hand" in note and "no effect" in note and "did not change" not in note


def test_other_shelves_are_empty_and_no_price_or_order_changes(lab):
    """8.9's words are about the two means over all SKU-days (P11). The one over the days with stock moves here, because it is over other items."""
    o, closed = lab.read("shifts", bitten(lab, days=on_every_level(moves(empty=((1, 4),)))))
    r = one(closed, "shifts", curve="s_b up")
    assert (r["mean_price"], r["mean_price_with_stock"], r["share_without_stock"]) == (1, near("656/663"), near("1/18"))
    assert "did not change" in one(o, "shifts", curve="s_b up")["note"]


def test_the_same_units_in_another_number_of_orders(lab):
    """D-0540. The units of a SKU-day and the price are as without a shift; one order of two cases stands for two of one, which the units an order alone show."""
    o, closed = lab.read("shifts", bitten(lab, days=on_every_level(moves(((2,) * 6, (0,) * 6, (0,) * 6)))))
    r = one(closed, "shifts", curve="s_b up")
    assert (r["mean_price"], r["units_per_sku_day"], r["units_per_order"]) == (1, 1, 2)
    assert not one(o, "shifts", curve="s_b up")["note"]


def test_the_range_over_the_worlds(lab):
    """The orders of the first world alone move. And where a ratio is not defined on one of the worlds, there is no range."""
    r = one(lab.read("shifts", bitten(lab, days=on_every_level(moves(LATER), moves())))[0], "shifts", curve="s_b up")
    assert (r["units_per_sku_day_range"], r["units_per_order_range"], r["mean_price_range"]) == ("1.000 to 1.452", "1.000 to 1.341", "1.000 to 1.000")


def test_a_ratio_that_is_not_defined_on_one_world(lab):
    """Without a shift the first world has no order and nothing on hand."""
    nothing = moves(((0,) * 6,) * 3, empty=[*np.ndindex(3, 6)])
    r = one(lab.read("shifts", bitten(lab, nominal={"days": {S.D1: nothing, S.D2: moves()}}))[0], "shifts", curve="s_b up")
    assert (r["units_per_sku_day"], r["mean_price_with_stock"], r["mean_price_range"]) == ("2.000", "1.000", "1.000 to 1.000")
    assert {r[f"{k}_range"] for k in ("units_per_sku_day", "units_per_order", "mean_price_with_stock")} == {""}


def test_the_exactly_planned_part_does_not_give_the_rest_away(lab, small_groups):
    """At lead time +4 five of the six items are on some SKU-pair that was not planned exactly at both levels; without a shift items 1, 2 and 4 are exact and
    four items are not on some pair. A limit of 4 closes the three exact ones there, and a limit of 3 opens them."""
    inputs = bitten(lab)
    for ten, there in (4, False), (3, True):
        small_groups(ten)
        assert ("mean_price" in one(lab.read("shifts", inputs)[0], "shifts_exact_at_both", curve="f_S up")) == there


def test_no_sku_pair_is_exact_at_both_levels(lab):
    o, closed = lab.read("shifts", bitten(lab, plans=("base-stock-7",) * 6))
    r = one(o, "shifts_exact_at_both", curve="s_b up")
    assert (r["items"], r["sku_pairs"], r["mean_price"], r["units_per_order"]) == (0, 0, "", "") and one(closed, "shifts_kind_changed", curve="s_b up")["sku_pairs"] == 12


SHIFTED = {
    "no recorded days": ({"days": None}, "D1-1.*recorded days"),
    "days that do not show the stock": ({"days": on_every_level({k: v for k, v in moves().items() if k != "on_hand_end"})}, "D1-1.*recorded days"),
    "another seed": ({"seeds": (1001,)}, r"/D1-1\.s_b\.0\.333/1001/-.*another seed than 1000"),
    "another number of items": ({"plans": ("exact",) * 5}, r"/D1-1\.s_b\.0\.333/1000/-.*another number of SKUs"),
    "a family is missing": ({"levels": LEVELS[:-1]}, "s_c up"),
    "two levels of a family": ({"levels": [*LEVELS, ("s_D", 0.6)]}, "more levels of s_D up than its outermost one "),
    "three levels of the lead time": ({"levels": [*LEVELS, ("d_L", 5)]}, r"more levels of d_L up than its outermost one and \+4"),
    "lead time without +4": ({"levels": [x for x in LEVELS if x != ("d_L", 4)]}, r"no input is on a world with the lead time at \+4"),
    "a world is missing at a level": ({"leave_out": [("f_S", 2.0, "D2-1")]}, "f_S up.*D2-1"),
    "the nominal episode is missing": ({"nominal": {"on": ("D1-1",), "days": {"D1-1": moves()}}}, "D2-1"),
    "one world": ({"leave_out": [(*level, "D2-1") for level in LEVELS], "nominal": {"on": ("D1-1",), "days": {"D1-1": moves()}}}, "the inputs have 1 dev world, and the evaluator has 2"),
    "the other pricing regime": ({"change": lambda records, skus: records[0].update(shift_family=None, shift_level=None, pricing_regime="constrained")},
                                 r"/D1-1\.s_b\.0\.333/1000/-.*no development world that this program reads"),
    "no recorded days without a shift": ({"nominal": {"days": None}}, "D1-1/1000.*recorded days"),
}


@pytest.mark.parametrize("case", SHIFTED)
def test_what_the_bite_check_refuses(lab, case):
    more, words = SHIFTED[case]
    lab.refused("shifts", bitten(lab, **more), words)


def test_the_bite_check_reads_the_planner_alone(lab):
    runs = bitten(lab)
    lab.refused("shifts", [*runs, lab.run("naive", kind="official", campaign="pilot-v1")], "naive")
    lab.refused("shifts", [*runs, lab.run("oracle", kind="dev", on=("D1-1",), seeds=(1000,))], "/D1-1/1000/-.*another run has this episode too")
    late = lab.run("oracle", kind="dev", on=("D1-1",), seeds=(1001,))
    lab.refused("shifts", [*runs, late], f"{late} is an input, and no table of this program reads it")


# ------------------------------------------------------------------------------------------------- all of it on simulated stores
def by_the_runner(lab, arm, paths, kind="dev", campaign=None):
    """The runner's run of an arm on these worlds, each with one seed, and its start and its end in the ledger. (its ID, its folder)."""
    run, cmd = f"R-{arm}", ["-m", "experiments.evaluate", "--arm", arm, "--world", *map(str, paths), "--seeds", str(TIMES[0]), *(["--campaign", campaign] if campaign else [])]
    lab.event("run_start", "run-operator", {"run_id": run, "arm": arm, "kind": kind, "worlds": "dev", "campaign": campaign, "inputs": [], "freezes": {}, "config_sha": None,
                                            "seed": None, "cmd": ["python", *cmd]})
    folder, done = played(lab.runs.parent, run, *cmd, kind=kind)
    assert done.returncode == 0, done.stderr
    lab.event("run_end", "run-operator", {"run_id": run, "exit": 0, "seconds": 1.0, "files": {
        f.relative_to(folder).as_posix(): {"sha": R.sha(f), "bytes": f.stat().st_size} for f in folder.rglob("*") if f.is_file()}})
    return run, folder


def test_the_reports_on_simulated_stores(simulated, tmp_path):
    """The runner's own files of the four reference arms and of attempt 0, for `first` and `versions`: every figure by pair equals one from those files."""
    lab = C.Lab(tmp_path / "lab")
    d = lab.decision(f"Attempt 0 has the sha256 {simulated.digest}.")
    runs = {arm: by_the_runner(lab, arm, [simulated.root / f"{name}.json" for name in STORES])[0] for arm in ("naive", "oracle", "hindsight", "oracle-list", "heuristic")}
    for mode in ("first", "versions"):
        begin(lab, f"R-{mode}")
    lab.save()
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"stale": {}, "attempts": {"heuristic": {"attempt_0": [runs["heuristic"]], "decision": d, "hash": simulated.digest, "stale": {}, "no_attempt": {}}}}))

    def report(mode, arms):
        folder, done = played(tmp_path, f"R-{mode}", "-c", PROGRAM.format(1, ""), mode, "--ledger", str(lab.ledger), "--runs", str(lab.runs), kind="analysis",
                              files={"HARNESS_CONFIG": str(config), "HARNESS_INPUTS": ",".join(runs[a] for a in arms)})
        assert done.returncode == 0, done.stderr
        return json.loads((folder / "constructed_result.json").read_text())
    own = {arm: {f"{r['world_id']}/{r['eval_seed']}": r for r in map(json.loads, (lab.runs / run / "episodes.jsonl").read_text().splitlines())} for arm, run in runs.items()}
    gap = {p: own["oracle"][p]["profit"] - own["naive"][p]["profit"] for p in own["naive"]}
    o = report("first", REFERENCES)
    assert {r["pair"]: float(r["D"]) for r in rows(o, "gap_by_pair")} == pytest.approx(gap, abs=0.051)
    assert {r["pair"]: float(r["D_h_over_D"]) for r in rows(o, "gap_by_pair")} == pytest.approx(
        {p: (own["hindsight"][p]["hindsight_bound"] - own["naive"][p]["profit"]) / d for p, d in gap.items()}, abs=0.00051)
    o = report("versions", runs)
    for arm, name in ("oracle-list", "oracle-list"), ("heuristic", "heuristic, attempt 0"):
        assert float(one(o, "scores", arm=name)["mean"]) == pytest.approx(np.mean([(own[arm][p]["profit"] - own["naive"][p]["profit"]) / d for p, d in gap.items()]), abs=0.00051)


def test_the_shifted_worlds_and_the_bite_check_on_simulated_stores(tmp_path):
    """`move` writes the shifted worlds of two simulated stores, the runner plays the planner on them and on the two without a shift in one official run, and `shifts`
    reads what it recorded. The three figures are worked out again from the prices that were paid. Two of the nine family-directions, to save time."""
    lab, index = C.Lab(tmp_path / "lab"), index_of(tmp_path / "set", *STORES)
    program = PROGRAM.format(1, "from analysis import confirm\nconfirm.DIRECTIONS = [('s_b', 'down'), ('d_L', 'up')]")
    out, done = played(tmp_path, "R-move", "-c", program, "move", "--index", str(index))
    assert done.returncode == 0, done.stderr
    files = {f.stem: f for f in (*(index.parent / f"open/dev/{name}.json" for name in STORES), *(out / "blobs").glob("Q*.json"))}
    run, folder = by_the_runner(lab, "oracle", files.values(), "official", "pilot-v1")
    begin(lab, "R-shifts")
    lab.save()
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"stale": {}}))
    out, done = played(tmp_path, "R-shifts", "-c", program, "shifts", "--ledger", str(lab.ledger), "--runs", str(lab.runs), kind="analysis",
                       files={"HARNESS_CONFIG": str(config), "HARNESS_INPUTS": run})
    assert done.returncode == 0, done.stderr
    o, closed = (json.loads((out / name).read_text()) for name in ("constructed_result.json", "blobs/constructed_closed.json"))

    plans = {r["world_id"]: [x["method"] for x in r["reference_report"]["skus"]] for r in map(json.loads, (folder / "by_sku.jsonl").read_text().splitlines())}

    def figures(worlds):
        price, units, there = [], [], []
        for name in worlds:
            world, days = json.loads(files[name].read_text()), np.load(folder / "trajectories" / f"{name}__seed1000.npz")
            grid, paid = np.array(world["price_grid"]), days["price"] / world["skus"]["list_price"]
            price.append(grid[np.abs(paid[..., None] - grid).argmin(2)])  # 8.6: the grid's multiplier, and a price is that to the cent
            units.append(days["order_placed"] * world["skus"]["case_pack"])
            there.append(days["sales"] + days["spoiled"] + days["on_hand_end"] > 0)
        price, units, there = map(np.concatenate, (price, units, there))
        return np.array([price.mean(), price[there].mean(), units.mean(), units[units > 0].mean()]), 1 - there.mean()
    table, (plain, bare) = rows(closed, "shifts"), figures(STORES)
    assert [(r["curve"], r["level"]) for r in table] == [("s_b down", 1 / 3), ("d_L up", 4), ("d_L up", 6)] and len(files) == 8
    for r, shown in zip(table, rows(o, "shifts"), strict=True):
        there = {name: f for name, f in files.items() if (shift := json.loads(f.read_text())["shift"]) and (shift["factor"], shift["value"]) == (r["curve"].split()[0], r["level"])}
        own, empty = figures(there)
        own = own / plain
        assert len(there) == 2 and [r[k] for k in ("mean_price", "mean_price_with_stock", "units_per_sku_day", "units_per_order")] == pytest.approx(own.tolist())
        assert (r["share_without_stock_nominal"], r["share_without_stock"]) == (pytest.approx(bare), pytest.approx(empty))
        assert shown["mean_price"] == f"{own[0]:.3f}" and bool(shown["note"]) == (np.abs(own - 1).max() < 1e-9)
        exact = one(closed, "shifts_exact_at_both", curve=r["curve"], level=r["level"])
        assert exact["sku_pairs"] == sum(a == b == "exact" for name in there for a, b in zip(plans[name], plans[name.split(".")[0]], strict=True))
    assert table[0]["mean_price"] > 1.05  # demand that moves less with the price makes the planner dearer
    late = table[1]  # at +4: fewer SKU-days open empty than without a shift, and a part of the mean price's move is theirs (P13)
    assert late["level"] == 4 and 0 < late["share_without_stock"] < 0.05 < late["share_without_stock_nominal"] < 0.1
    assert 1.005 < late["mean_price_with_stock"] < late["mean_price"] < 1.03
